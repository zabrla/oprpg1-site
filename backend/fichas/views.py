import secrets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from bson import ObjectId
from django.contrib.auth.hashers import make_password, check_password
from pymongo.errors import DuplicateKeyError
from .mongo import personagens_collection, usuarios_collection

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

def get_usuario_autenticado(request):
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header.replace("Bearer ", "", 1).strip()
    if not token:
        return None
    return usuarios_collection.find_one({"token": token})

def formatar_ficha(doc):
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

class RegistroUsuarioView(APIView):
    def post(self, request):
        username = request.data.get("username", "").strip().lower()
        nome_exibicao = request.data.get("nome_exibicao", "").strip() or username
        senha = request.data.get("senha", "")

        if len(username) < 3:
            return Response(
                {"erro": "O nome de usuário deve ter pelo menos 3 caracteres."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if len(senha) < 4:
            return Response(
                {"erro": "A senha deve ter pelo menos 4 caracteres."},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = secrets.token_hex(32)
        novo_usuario = {
            "username": username,
            "nome_exibicao": nome_exibicao,
            "senha_hash": make_password(senha),
            "token": token,
        }

        try:
            res = usuarios_collection.insert_one(novo_usuario)
        except DuplicateKeyError:
            return Response(
                {"erro": "Este nome de usuário já está em uso."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "user_id": str(res.inserted_id),
            "username": username,
            "nome_exibicao": nome_exibicao,
            "token": token,
        }, status=status.HTTP_201_CREATED)

class LoginUsuarioView(APIView):
    def post(self, request):
        username = request.data.get("username", "").strip().lower()
        senha = request.data.get("senha", "")

        usuario = usuarios_collection.find_one({"username": username})
        if not usuario or not check_password(senha, usuario.get("senha_hash", "")):
            return Response(
                {"erro": "Usuário ou senha inválidos."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token = secrets.token_hex(32)
        usuarios_collection.update_one(
            {"_id": usuario["_id"]},
            {"$set": {"token": token}}
        )

        return Response({
            "user_id": str(usuario["_id"]),
            "username": usuario["username"],
            "nome_exibicao": usuario.get("nome_exibicao", usuario["username"]),
            "token": token,
        })

class PersonagemListCreateView(APIView):
    def get(self, request):
        usuario = get_usuario_autenticado(request)
        if not usuario:
            return Response({"erro": "Não autenticado."}, status=status.HTTP_401_UNAUTHORIZED)

        user_id_str = str(usuario["_id"])
        fichas = [formatar_ficha(doc) for doc in personagens_collection.find({"user_id": user_id_str})]
        return Response(fichas)

    def post(self, request):
        usuario = get_usuario_autenticado(request)
        if not usuario:
            return Response({"erro": "Não autenticado."}, status=status.HTTP_401_UNAUTHORIZED)

        user_id_str = str(usuario["_id"])
        dados = request.data
        classe = dados.get("classe", "Combatente")
        regras = REGRAS_CLASSES.get(classe, REGRAS_CLASSES["Combatente"])

        agilidade = int(dados.get("agilidade", 1))
        forca = int(dados.get("forca", 1))
        intelecto = int(dados.get("intelecto", 1))
        presenca = int(dados.get("presenca", 1))
        vigor = int(dados.get("vigor", 1))

        atributos_lista = [agilidade, forca, intelecto, presenca, vigor]
        if any(a < 0 or a > 3 for a in atributos_lista):
            return Response(
                {"erro": "No nível inicial, cada atributo deve estar entre 0 e 3."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if atributos_lista.count(0) > 1:
            return Response(
                {"erro": "Você só pode reduzir no máximo um atributo para 0."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if sum(atributos_lista) != 9:
            return Response(
                {"erro": "A soma dos atributos iniciais deve ser 9 (5 base + 4 pontos distribuídos)."},
                status=status.HTTP_400_BAD_REQUEST
            )

        pv_max = regras["pv_base"] + vigor
        pe_max = regras["pe_base"] + presenca
        san_max = regras["san_base"]

        pericias_origem = dados.get("pericias_origem", [])
        pericias_completas = {}

        for p in TODAS_PERICIAS:
            treinada_pela_origem = False
            for po in pericias_origem:
                if po == p or (p == "Profissão" and po.startswith("Profissão")):
                    treinada_pela_origem = True
                    break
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
            "sobre": {
                "aparencia": "",
                "personalidade": "",
                "lore": "",
                "objetivo": ""
            },
            "notas": [],
        }
        resultado = personagens_collection.insert_one(nova_ficha)
        nova_ficha["_id"] = resultado.inserted_id
        return Response(formatar_ficha(nova_ficha), status=status.HTTP_201_CREATED)

class PersonagemDetailView(APIView):
    def get(self, request, pk):
        usuario = get_usuario_autenticado(request)
        if not usuario:
            return Response({"erro": "Não autenticado."}, status=status.HTTP_401_UNAUTHORIZED)

        doc = personagens_collection.find_one({"_id": ObjectId(pk), "user_id": str(usuario["_id"])})
        if not doc:
            return Response({"erro": "Ficha não encontrada"}, status=status.HTTP_404_NOT_FOUND)
        return Response(formatar_ficha(doc))

    def patch(self, request, pk):
        usuario = get_usuario_autenticado(request)
        if not usuario:
            return Response({"erro": "Não autenticado."}, status=status.HTTP_401_UNAUTHORIZED)

        dados_atualizar = dict(request.data)
        dados_atualizar.pop("user_id", None)
        dados_atualizar.pop("_id", None)
        dados_atualizar.pop("id", None)

        resultado = personagens_collection.update_one(
            {"_id": ObjectId(pk), "user_id": str(usuario["_id"])},
            {"$set": dados_atualizar}
        )
        if resultado.matched_count == 0:
            return Response({"erro": "Ficha não encontrada"}, status=status.HTTP_404_NOT_FOUND)
        doc_atualizado = personagens_collection.find_one({"_id": ObjectId(pk)})
        return Response(formatar_ficha(doc_atualizado))

    def delete(self, request, pk):
        usuario = get_usuario_autenticado(request)
        if not usuario:
            return Response({"erro": "Não autenticado."}, status=status.HTTP_401_UNAUTHORIZED)

        personagens_collection.delete_one({"_id": ObjectId(pk), "user_id": str(usuario["_id"])})
        return Response(status=status.HTTP_204_NO_CONTENT)