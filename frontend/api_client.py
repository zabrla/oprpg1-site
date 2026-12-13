import os
import hashlib
import secrets
import streamlit as st
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from bson import ObjectId

REGRAS_CLASSES = {
    "Combatente": {
        "pv_base": 20,
        "pe_base": 2,
        "san_base": 12,
        "proficiencias": "Armas simples, armas táticas e proteções leves."
    },
    "Especialista": {
        "pv_base": 16,
        "pe_base": 3,
        "san_base": 16,
        "proficiencias": "Armas simples e proteções leves."
    },
    "Ocultista": {
        "pv_base": 12,
        "pe_base": 4,
        "san_base": 20,
        "proficiencias": "Armas simples."
    },
    "Sobrevivente": {
        "pv_base": 8,
        "pe_base": 2,
        "san_base": 8,
        "proficiencias": "Varia conforme a origem e o histórico do personagem."
    },
}

PROTECOES_DEFESA = {
    "Nenhuma": 0,
    "Proteção Leve": 5,
    "Proteção Pesada": 10,
    "Escudo": 2,
    "Proteção Leve + Escudo": 7,
    "Proteção Pesada + Escudo": 12,
}

TODAS_PERICIAS = [
    "Acrobacia", "Adestramento", "Artes", "Atletismo", "Atualidades",
    "Ciências", "Crime", "Diplomacia", "Enganação", "Fortitude",
    "Furtividade", "Iniciativa", "Intimidação", "Intuição", "Investigação",
    "Luta", "Medicina", "Ocultismo", "Percepção", "Pilotagem",
    "Pontaria", "Profissão", "Reflexos", "Religião", "Sobrevivência",
    "Tática", "Tecnologia", "Vontade"
]

def _obter_mongo_uri():
    try:
        if "MONGO_URI" in st.secrets:
            return str(st.secrets["MONGO_URI"]).strip()
    except Exception:
        pass
    return os.getenv("MONGO_URI", "mongodb://localhost:27017/").strip()

@st.cache_resource
def _get_db():
    client = MongoClient(_obter_mongo_uri())
    db = client["oprpg_db"]
    db["usuarios"].create_index("username", unique=True)
    return db

def _hash_senha(senha, salt=None):
    if not salt:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return f"{salt}${digest}"

def _verificar_senha(senha, armazenada):
    if "$" not in armazenada:
        return False
    salt, _ = armazenada.split("$", 1)
    return secrets.compare_digest(_hash_senha(senha, salt), armazenada)

def _formatar_ficha(doc):
    doc = dict(doc)
    doc["id"] = str(doc.pop("_id"))
    agilidade = doc.get("agilidade", 1)
    forca = doc.get("forca", 1)
    presenca = doc.get("presenca", 1)
    nex = doc.get("nex", 5)
    classe = doc.get("classe", "Combatente")

    protecao = doc.get("protecao", "Nenhuma")
    bonus_protecao = PROTECOES_DEFESA.get(protecao, 0)
    bonus_defesa = doc.get("bonus_defesa", 0)
    defesa_total = 10 + agilidade + bonus_protecao + bonus_defesa

    pericias = doc.get("pericias", {})
    fortitude_dados = pericias.get("Fortitude", {})
    reflexos_dados = pericias.get("Reflexos", {})

    fortitude_treino = fortitude_dados.get("treino", 0)
    fortitude_total = fortitude_treino + fortitude_dados.get("outros", 0)

    reflexos_treino = reflexos_dados.get("treino", 0)
    reflexos_total = reflexos_treino + reflexos_dados.get("outros", 0)

    limite_pe = 1 if classe == "Sobrevivente" else max(1, nex // 5)

    doc["defesa"] = defesa_total
    doc["bloqueio"] = fortitude_total if fortitude_treino > 0 else 0
    doc["esquiva"] = (defesa_total + reflexos_total) if reflexos_treino > 0 else defesa_total
    doc["limite_pe"] = limite_pe
    doc["dt_rituais"] = 10 + limite_pe + presenca
    doc["carga_max"] = 2 if forca == 0 else forca * 5

    if "proficiencias" not in doc or not doc["proficiencias"]:
        doc["proficiencias"] = REGRAS_CLASSES.get(classe, REGRAS_CLASSES["Combatente"])["proficiencias"]
    if "resistencias" not in doc:
        doc["resistencias"] = ""
    if "protecao" not in doc:
        doc["protecao"] = "Nenhuma"
    if "bonus_defesa" not in doc:
        doc["bonus_defesa"] = 0
    if "habilidades_extras" not in doc:
        doc["habilidades_extras"] = []
    if "rituais" not in doc:
        doc["rituais"] = []
    if "inventario" not in doc:
        doc["inventario"] = []
    if "sobre" not in doc:
        doc["sobre"] = {"aparencia": "", "personalidade": "", "lore": "", "objetivo": ""}
    if "notas" not in doc:
        doc["notas"] = []

    return doc

class LocalResponse:
    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self._data = data if data is not None else {}

    def json(self):
        return self._data

API_ROOT = "db://oprpg"
API_BASE = f"{API_ROOT}/personagens/"
API_LOGIN = f"{API_ROOT}/auth/login/"
API_REGISTRAR = f"{API_ROOT}/auth/registrar/"

def _get_usuario_sessao():
    token = st.session_state.get("auth_token", "")
    if not token:
        return None
    db = _get_db()
    return db["usuarios"].find_one({"token": token})

def _extrair_pk(url):
    partes = [p for p in url.rstrip("/").split("/") if p]
    return partes[-1]

def api_get(url):
    usuario = _get_usuario_sessao()
    if not usuario:
        return LocalResponse(401, {"erro": "Não autenticado."})
    db = _get_db()
    user_id_str = str(usuario["_id"])
    if url.rstrip("/") == API_BASE.rstrip("/"):
        fichas = [_formatar_ficha(d) for d in db["personagens"].find({"user_id": user_id_str})]
        return LocalResponse(200, fichas)
    pk = _extrair_pk(url)
    doc = db["personagens"].find_one({"_id": ObjectId(pk), "user_id": user_id_str})
    if not doc:
        return LocalResponse(404, {"erro": "Ficha não encontrada."})
    return LocalResponse(200, _formatar_ficha(doc))

def api_post(url, json_data):
    db = _get_db()
    if url.rstrip("/") == API_REGISTRAR.rstrip("/"):
        username = json_data.get("username", "").strip().lower()
        nome_exibicao = json_data.get("nome_exibicao", "").strip() or username
        senha = json_data.get("senha", "")
        if len(username) < 3:
            return LocalResponse(400, {"erro": "O nome de usuário deve ter pelo menos 3 caracteres."})
        if len(senha) < 4:
            return LocalResponse(400, {"erro": "A senha deve ter pelo menos 4 caracteres."})
        token = secrets.token_hex(32)
        novo_usuario = {
            "username": username,
            "nome_exibicao": nome_exibicao,
            "senha_hash": _hash_senha(senha),
            "token": token,
        }
        try:
            res = db["usuarios"].insert_one(novo_usuario)
        except DuplicateKeyError:
            return LocalResponse(400, {"erro": "Este nome de usuário já está em uso."})
        return LocalResponse(201, {
            "user_id": str(res.inserted_id),
            "username": username,
            "nome_exibicao": nome_exibicao,
            "token": token,
        })

    if url.rstrip("/") == API_LOGIN.rstrip("/"):
        username = json_data.get("username", "").strip().lower()
        senha = json_data.get("senha", "")
        usuario = db["usuarios"].find_one({"username": username})
        if not usuario or not _verificar_senha(senha, usuario.get("senha_hash", "")):
            return LocalResponse(401, {"erro": "Usuário ou senha inválidos."})
        token = secrets.token_hex(32)
        db["usuarios"].update_one({"_id": usuario["_id"]}, {"$set": {"token": token}})
        return LocalResponse(200, {
            "user_id": str(usuario["_id"]),
            "username": usuario["username"],
            "nome_exibicao": usuario.get("nome_exibicao", usuario["username"]),
            "token": token,
        })

    usuario = _get_usuario_sessao()
    if not usuario:
        return LocalResponse(401, {"erro": "Não autenticado."})

    user_id_str = str(usuario["_id"])
    dados = json_data
    classe = dados.get("classe", "Combatente")
    regras = REGRAS_CLASSES.get(classe, REGRAS_CLASSES["Combatente"])

    agilidade = int(dados.get("agilidade", 1))
    forca = int(dados.get("forca", 1))
    intelecto = int(dados.get("intelecto", 1))
    presenca = int(dados.get("presenca", 1))
    vigor = int(dados.get("vigor", 1))

    atributos_lista = [agilidade, forca, intelecto, presenca, vigor]
    if any(a < 0 or a > 3 for a in atributos_lista):
        return LocalResponse(400, {"erro": "No nível inicial, cada atributo deve estar entre 0 e 3."})
    if atributos_lista.count(0) > 1:
        return LocalResponse(400, {"erro": "Você só pode reduzir no máximo um atributo para 0."})
    if sum(atributos_lista) != 9:
        return LocalResponse(400, {"erro": "A soma dos atributos iniciais deve ser 9 (5 base + 4 pontos distribuídos)."})

    pv_max = regras["pv_base"] + vigor
    pe_max = regras["pe_base"] + presenca
    san_max = regras["san_base"]

    pericias_origem = dados.get("pericias_origem", [])
    pericias_completas = {}
    for p in TODAS_PERICIAS:
        treinada_pela_origem = any(
            po == p or (p == "Profissão" and po.startswith("Profissão"))
            for po in pericias_origem
        )
        pericias_completas[p] = {
            "treino": 5 if treinada_pela_origem else 0,
            "outros": 0,
            "origem": treinada_pela_origem
        }

    nova_ficha = {
        "user_id": user_id_str,
        "nome": dados.get("nome", "Agente Sem Nome"),
        "icone_base64": dados.get("icone_base64", ""),
        "origem": dados.get("origem", "Acadêmico"),
        "origem_poder": dados.get("origem_poder", ""),
        "origem_poder_desc": dados.get("origem_poder_desc", ""),
        "pericias_origem_raw": pericias_origem,
        "classe": classe,
        "classe_habilidades": dados.get("classe_habilidades", []),
        "habilidades_extras": [],
        "proficiencias": regras["proficiencias"],
        "trilha": dados.get("trilha", ""),
        "nex": 0 if classe == "Sobrevivente" else dados.get("nex", 5),
        "agilidade": agilidade,
        "forca": forca,
        "intelecto": intelecto,
        "presenca": presenca,
        "vigor": vigor,
        "pv_atual": pv_max,
        "pv_max": pv_max,
        "pe_atual": pe_max,
        "pe_max": pe_max,
        "san_atual": san_max,
        "san_max": san_max,
        "protecao": "Nenhuma",
        "bonus_defesa": 0,
        "resistencias": "",
        "pericias": pericias_completas,
        "inventario": [],
        "rituais": [],
        "sobre": {"aparencia": "", "personalidade": "", "lore": "", "objetivo": ""},
        "notas": [],
    }
    resultado = db["personagens"].insert_one(nova_ficha)
    nova_ficha["_id"] = resultado.inserted_id
    return LocalResponse(201, _formatar_ficha(nova_ficha))

def api_patch(url, json_data):
    usuario = _get_usuario_sessao()
    if not usuario:
        return LocalResponse(401, {"erro": "Não autenticado."})
    db = _get_db()
    pk = _extrair_pk(url)
    dados_atualizar = dict(json_data)
    dados_atualizar.pop("user_id", None)
    dados_atualizar.pop("_id", None)
    dados_atualizar.pop("id", None)
    resultado = db["personagens"].update_one(
        {"_id": ObjectId(pk), "user_id": str(usuario["_id"])},
        {"$set": dados_atualizar}
    )
    if resultado.matched_count == 0:
        return LocalResponse(404, {"erro": "Ficha não encontrada."})
    doc_atualizado = db["personagens"].find_one({"_id": ObjectId(pk)})
    return LocalResponse(200, _formatar_ficha(doc_atualizado))

def api_delete(url):
    usuario = _get_usuario_sessao()
    if not usuario:
        return LocalResponse(401, {"erro": "Não autenticado."})
    db = _get_db()
    pk = _extrair_pk(url)
    db["personagens"].delete_one({"_id": ObjectId(pk), "user_id": str(usuario["_id"])})
    return LocalResponse(204, {})