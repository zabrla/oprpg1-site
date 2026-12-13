import os
import sys
import streamlit as st

_FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _FRONTEND_DIR not in sys.path:
    sys.path.insert(0, _FRONTEND_DIR)

from dados import (
    API_BASE,
    PERICIAS_INFO,
    CATEGORIAS_ITEM,
    TIPOS_ITEM,
    PROFICIENCIAS_ARMA,
    TIPOS_ARMA,
    EMPUNHADURAS_ARMA,
    TIPOS_DANO_ARMA,
    ALCANCES_ARMA,
    TAGS_ITEM_GERAL,
    MODIFICACOES_ARMA_CORPO_DISPARO,
    MODIFICACOES_ARMA_FOGO,
    MODIFICACOES_MUNICAO,
    MODIFICACOES_PROTECAO,
    MODIFICACOES_GERAL,
    ELEMENTOS_RITUAIS,
)
from api_client import api_patch

CATALOGO_ITENS = []
try:
    import catalogo_itens as _cat_mod
    CATALOGO_ITENS = getattr(_cat_mod, "CATALOGO_ITENS", getattr(_cat_mod, "CATALOGO_OFICIAL", []))
except ImportError:
    CATALOGO_ITENS = [
        {"nome": "Faca", "tipo_item": "Arma", "proficiencia": "Armas Simples", "tipo_arma": "Corpo a Corpo", "empunhadura": "Leve", "dano": "1d4", "critico": "19", "multiplicador": "x2", "tipo_dano": "Corte", "alcance": "Curto", "categoria": "0", "espacos": 1.0, "detalhes": "Pode ser arremessada."},
        {"nome": "Bastão", "tipo_item": "Arma", "proficiencia": "Armas Simples", "tipo_arma": "Corpo a Corpo", "empunhadura": "Uma Mão", "dano": "1d6", "critico": "20", "multiplicador": "x2", "tipo_dano": "Impacto", "alcance": "Corpo a Corpo", "categoria": "0", "espacos": 1.0, "detalhes": "Pode ser usado com duas mãos (1d8)."},
        {"nome": "Pistola", "tipo_item": "Arma", "proficiencia": "Armas Simples", "tipo_arma": "Fogo", "empunhadura": "Leve", "dano": "1d12", "critico": "18", "multiplicador": "x2", "tipo_dano": "Balístico", "alcance": "Curto", "categoria": "I", "espacos": 1.0, "detalhes": "Usa balas curtas."},
        {"nome": "Revólver", "tipo_item": "Arma", "proficiencia": "Armas Simples", "tipo_arma": "Fogo", "empunhadura": "Leve", "dano": "2d6", "critico": "19", "multiplicador": "x3", "tipo_dano": "Balístico", "alcance": "Curto", "categoria": "I", "espacos": 1.0, "detalhes": "Usa balas curtas."},
        {"nome": "Katana", "tipo_item": "Arma", "proficiencia": "Armas Táticas", "tipo_arma": "Corpo a Corpo", "empunhadura": "Uma Mão", "dano": "1d10", "critico": "19", "multiplicador": "x2", "tipo_dano": "Corte", "alcance": "Corpo a Corpo", "categoria": "I", "espacos": 2.0, "detalhes": "Ágil. Veterano em Luta pode usar com uma mão."},
        {"nome": "Fuzil de Assalto", "tipo_item": "Arma", "proficiencia": "Armas Táticas", "tipo_arma": "Fogo", "empunhadura": "Duas Mãos", "dano": "2d10", "critico": "19", "multiplicador": "x3", "tipo_dano": "Balístico", "alcance": "Médio", "categoria": "II", "espacos": 2.0, "detalhes": "Automática. Usa balas longas."},
        {"nome": "Proteção Leve", "tipo_item": "Proteção", "defesa_bonus": 5, "categoria": "I", "espacos": 2.0, "detalhes": "Jaqueta de couro pesado ou colete de kevlar."},
        {"nome": "Proteção Pesada", "tipo_item": "Proteção", "defesa_bonus": 10, "categoria": "II", "espacos": 5.0, "detalhes": "RD 2 a balístico, corte, impacto e perfuração. Penalidade -5 em perícias de AGI."},
        {"nome": "Escudo", "tipo_item": "Proteção", "defesa_bonus": 2, "categoria": "0", "espacos": 2.0, "detalhes": "Precisa ser empunhado em uma mão."},
        {"nome": "Balas Curtas", "tipo_item": "Munição", "categoria": "0", "espacos": 1.0, "detalhes": "Dura uma cena."},
        {"nome": "Balas Longas", "tipo_item": "Munição", "categoria": "I", "espacos": 1.0, "detalhes": "Dura uma cena."},
        {"nome": "Cartuchos", "tipo_item": "Munição", "categoria": "I", "espacos": 1.0, "detalhes": "Para espingardas. Dura uma cena."},
        {"nome": "Kit de Perícia", "tipo_item": "Geral", "tag": "Itens Operacionais", "categoria": "0", "espacos": 1.0, "detalhes": "Necessário para usar certas perícias sem penalidade."},
        {"nome": "Lanterna Tática", "tipo_item": "Geral", "tag": "Itens Operacionais", "categoria": "I", "espacos": 1.0, "detalhes": "Ilumina cone de 9m; pode ofuscar por 1 rodada."},
        {"nome": "Cicatrizante", "tipo_item": "Geral", "tag": "Itens Operacionais", "categoria": "I", "espacos": 1.0, "detalhes": "Ação padrão recupera 2d8+2 PV."},
        {"nome": "Componentes Ritualísticos", "tipo_item": "Geral", "tag": "Itens Paranormais", "categoria": "0", "espacos": 1.0, "detalhes": "Necessários para conjurar rituais de um elemento."},
        {"nome": "Amuleto Sagrado", "tipo_item": "Geral", "tag": "Acessórios", "categoria": "0", "espacos": 1.0, "detalhes": "+2 em Religião e Vontade."},
    ]

def alternar_item_combate(ficha_id, inventario_atual, idx_item):
    ficha_url = f"{API_BASE}{ficha_id}/"
    nova_lista = []
    for i, item in enumerate(inventario_atual):
        copia = dict(item)
        if i == idx_item:
            copia["em_combate"] = st.session_state[f"chk_comb_{ficha_id}_{idx_item}"]
        nova_lista.append(copia)
    api_patch(ficha_url, {"inventario": nova_lista})

def calcular_categoria_final(cat_base, qtd_mods):
    idx_base = CATEGORIAS_ITEM.index(cat_base) if cat_base in CATEGORIAS_ITEM else 0
    idx_final = min(len(CATEGORIAS_ITEM) - 1, idx_base + qtd_mods)
    return CATEGORIAS_ITEM[idx_final]

def formatar_lista_mods(mods_raw):
    if isinstance(mods_raw, list):
        return ", ".join(m.split(" (")[0] for m in mods_raw)
    return str(mods_raw) if mods_raw else ""

def renderizar_aba_inventario(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"

    inventario_atual = ficha.get("inventario", [])
    carga_usada = sum(float(item.get("espacos", 0)) for item in inventario_atual)
    carga_max = ficha.get("carga_max", 5)

    col_esq, col_dir = st.columns([1.05, 1.35], gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown(
                """
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Arsenal &amp; Catálogo</h4>
                    <span class="bs-pill-badge">EQUIPAMENTOS</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            chave_modo_inv = f"modo_inv_{ficha_id}"
            if chave_modo_inv not in st.session_state:
                st.session_state[chave_modo_inv] = "adicionar"

            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button(
                    "Buscar no Catálogo",
                    key=f"btn_abrir_add_inv_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_inv] == "adicionar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_inv] = "adicionar"
                    st.rerun()
            with b2:
                if st.button(
                    "Criar Personalizado",
                    key=f"btn_abrir_criar_inv_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_inv] == "criar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_inv] = "criar"
                    st.rerun()

            st.write("")

            if st.session_state[chave_modo_inv] == "adicionar":
                c_busca, c_limpar = st.columns([3.4, 1.1], vertical_alignment="center")
                with c_busca:
                    busca_inv = st.text_input(
                        "Buscar item",
                        placeholder="Nome, tag ou efeito...",
                        key=f"busca_inv_{ficha_id}",
                        label_visibility="collapsed",
                    ).strip().lower()
                with c_limpar:
                    if st.button("Limpar", key=f"limpar_inv_{ficha_id}", type="secondary", use_container_width=True):
                        st.session_state[f"pills_inv_tipo_{ficha_id}"] = []
                        st.session_state[f"busca_inv_{ficha_id}"] = ""
                        st.rerun()

                tipos_marcados = st.pills(
                    "Tipo de Equipamento",
                    TIPOS_ITEM,
                    selection_mode="multi",
                    key=f"pills_inv_tipo_{ficha_id}",
                )

                ativar_combate_cat = st.toggle(
                    "Ativar na coluna de Combate ao adicionar",
                    value=False,
                    key=f"tgl_cat_combate_{ficha_id}",
                )

                st.write("")

                if not tipos_marcados and not busca_inv:
                    st.markdown(
                        """
                        <div class="rounded-4 p-3 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                            <div class="text-secondary small">Selecione uma pílula acima ou digite na busca para listar os equipamentos.</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    itens_filtrados = [
                        it for it in CATALOGO_ITENS
                        if (not tipos_marcados or it.get("tipo_item") in tipos_marcados)
                        and (
                            not busca_inv
                            or busca_inv in it.get("nome", "").lower()
                            or busca_inv in it.get("detalhes", "").lower()
                            or busca_inv in it.get("tag", "").lower()
                        )
                    ]

                    st.caption(f"{len(itens_filtrados)} equipamento(s)")

                    if not itens_filtrados:
                        st.info("Nenhum equipamento encontrado.")
                    else:
                        with st.container(height=580, border=False):
                            for idx_cat, item_cat in enumerate(itens_filtrados):
                                with st.container(border=True):
                                    tipo_c = item_cat.get("tipo_item", "Geral")
                                    cat_c = item_cat.get("categoria", "0")
                                    esp_c = item_cat.get("espacos", 1)
                                    st.markdown(
                                        f"""
                                        <div class="mb-2">
                                            <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                                {tipo_c}
                                            </span>
                                            <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                                Cat {cat_c} • {esp_c:g} esp.
                                            </span>
                                        </div>
                                        <div class="text-white fw-bold mb-1">{item_cat['nome']}</div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                    sub_c = []
                                    if tipo_c == "Arma":
                                        if item_cat.get("dano"):
                                            sub_c.append(f"Dano: {item_cat['dano']} ({item_cat.get('tipo_dano', '')})")
                                        if item_cat.get("critico"):
                                            sub_c.append(f"Crítico: {item_cat['critico']}/{item_cat.get('multiplicador', 'x2')}")
                                        if item_cat.get("alcance"):
                                            sub_c.append(f"Alcance: {item_cat['alcance']}")
                                    elif tipo_c == "Proteção":
                                        sub_c.append(f"Defesa: +{item_cat.get('defesa_bonus', 0)}")
                                    elif tipo_c == "Geral" and item_cat.get("tag"):
                                        sub_c.append(f"Tag: {item_cat['tag']}")
                                    elif tipo_c == "Item Amaldiçoado" and item_cat.get("elemento"):
                                        sub_c.append(f"Elemento: {item_cat['elemento']}")
                                    if item_cat.get("detalhes"):
                                        sub_c.append(item_cat["detalhes"])
                                    if sub_c:
                                        st.caption(" | ".join(sub_c))
                                    if st.button("Adicionar ao Inventário", key=f"inv_cat_add_{ficha_id}_{idx_cat}_{item_cat['nome']}", type="primary", use_container_width=True):
                                        novo_item = dict(item_cat)
                                        novo_item["em_combate"] = ativar_combate_cat or (tipo_c == "Arma")
                                        api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                                        st.rerun()

            else:
                item_nome = st.text_input("Nome do Item *", key=f"in_nome_{ficha_id}", placeholder="Ex: Pistola, Katana, Colete Leve")
                tipo_item = st.selectbox("Tipo de Item *", TIPOS_ITEM, key=f"in_tipo_{ficha_id}")
                lista_pericias = list(PERICIAS_INFO.keys())

                if tipo_item == "Arma":
                    a1, a2 = st.columns(2, gap="small")
                    arma_prof = a1.selectbox("Proficiência", PROFICIENCIAS_ARMA, key=f"in_aprof_{ficha_id}")
                    arma_tipo = a2.selectbox("Tipo", TIPOS_ARMA, key=f"in_atipo_{ficha_id}")
                    arma_emp = st.selectbox("Empunhadura", EMPUNHADURAS_ARMA, key=f"in_aemp_{ficha_id}")

                    opcoes_mod_arma = MODIFICACOES_ARMA_FOGO if arma_tipo == "Fogo" else MODIFICACOES_ARMA_CORPO_DISPARO
                    arma_mods = st.multiselect("Modificações", opcoes_mod_arma, key=f"in_amods_{ficha_id}")

                    a4, a5 = st.columns(2, gap="small")
                    arma_dano = a4.text_input("Dano", key=f"in_adano_{ficha_id}", placeholder="Ex: 1d12")
                    arma_dano_sec = a5.text_input("Dano Secundário", key=f"in_adanosec_{ficha_id}", placeholder="Ex: 1d6 Fogo")

                    a6, a7 = st.columns(2, gap="small")
                    arma_crit = a6.text_input("Crítico", key=f"in_acrit_{ficha_id}", placeholder="Ex: 18")
                    arma_mult = a7.text_input("Multiplicador", key=f"in_amult_{ficha_id}", placeholder="Ex: x2")

                    a8, a9 = st.columns(2, gap="small")
                    arma_tipo_dano = a8.selectbox("Tipo de Dano", TIPOS_DANO_ARMA, key=f"in_atdano_{ficha_id}")
                    arma_alcance = a9.selectbox("Alcance", ALCANCES_ARMA, key=f"in_aalc_{ficha_id}")

                    idx_per_padrao = lista_pericias.index("Luta") if arma_tipo == "Corpo a Corpo" else lista_pericias.index("Pontaria")
                    arma_pericia = st.selectbox("Perícia do Teste", lista_pericias, index=idx_per_padrao, key=f"in_aper_{ficha_id}")

                    a12, a13 = st.columns(2, gap="small")
                    item_cat_base = a12.selectbox("Categoria Base", CATEGORIAS_ITEM, key=f"in_acat_{ficha_id}")
                    item_esp_base = a13.number_input("Espaços Base", min_value=0.0, max_value=20.0, value=1.0, step=0.5, key=f"in_aesp_{ficha_id}")

                    cat_final = calcular_categoria_final(item_cat_base, len(arma_mods))
                    esp_final = max(0.0, item_esp_base - (1.0 if any(m.startswith("Discreta") for m in arma_mods) else 0.0))
                    st.caption(f"Categoria Final: {cat_final} | Espaço Final: {esp_final:g}")

                    item_desc = st.text_input("Descrição (Opcional)", key=f"in_adesc_{ficha_id}")
                    item_combate = st.checkbox("Ativar na coluna de Combate", value=True, key=f"in_acomb_{ficha_id}")

                    if st.button("Adicionar Arma", type="primary", use_container_width=True, key=f"btn_add_arma_{ficha_id}"):
                        if item_nome.strip():
                            novo_item = {
                                "nome": item_nome.strip(),
                                "tipo_item": "Arma",
                                "proficiencia": arma_prof,
                                "tipo_arma": arma_tipo,
                                "empunhadura": arma_emp,
                                "dano": arma_dano.strip(),
                                "dano_secundario": arma_dano_sec.strip(),
                                "critico": arma_crit.strip(),
                                "multiplicador": arma_mult.strip(),
                                "tipo_dano": arma_tipo_dano,
                                "alcance": arma_alcance,
                                "melhoria": arma_mods,
                                "pericia_teste": arma_pericia,
                                "categoria": cat_final,
                                "espacos": esp_final,
                                "detalhes": item_desc.strip(),
                                "em_combate": item_combate,
                            }
                            api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                            st.rerun()
                        else:
                            st.error("Informe o nome da arma.")

                elif tipo_item == "Proteção":
                    prot_defesa = st.number_input("Defesa Base (+)", min_value=0, max_value=30, value=5, step=1, key=f"in_pdef_{ficha_id}")
                    p2, p3 = st.columns(2, gap="small")
                    item_cat_base = p2.selectbox("Categoria Base", CATEGORIAS_ITEM, index=1, key=f"in_pcat_{ficha_id}")
                    item_esp_base = p3.number_input("Espaços Base", min_value=0.0, max_value=20.0, value=2.0, step=0.5, key=f"in_pesp_{ficha_id}")

                    prot_mods = st.multiselect("Modificações", MODIFICACOES_PROTECAO, key=f"in_pmods_{ficha_id}")

                    def_final = prot_defesa + (2 if any(m.startswith("Reforçada") for m in prot_mods) else 0)
                    esp_final = max(
                        0.0,
                        item_esp_base
                        + (1.0 if any(m.startswith("Blindada") for m in prot_mods) else 0.0)
                        + (1.0 if any(m.startswith("Reforçada") for m in prot_mods) else 0.0)
                        - (1.0 if any(m.startswith("Discreta") for m in prot_mods) else 0.0),
                    )
                    cat_final = calcular_categoria_final(item_cat_base, len(prot_mods))
                    st.caption(f"Defesa Final: +{def_final} | Categoria: {cat_final} | Espaço: {esp_final:g}")

                    item_desc = st.text_input("Descrição (Opcional)", key=f"in_pdesc_{ficha_id}")
                    item_combate = st.checkbox("Ativar na coluna de Combate", value=False, key=f"in_pcomb_{ficha_id}")

                    if st.button("Adicionar Proteção", type="primary", use_container_width=True, key=f"btn_add_prot_{ficha_id}"):
                        if item_nome.strip():
                            novo_item = {
                                "nome": item_nome.strip(),
                                "tipo_item": "Proteção",
                                "defesa_bonus": def_final,
                                "melhoria": prot_mods,
                                "categoria": cat_final,
                                "espacos": esp_final,
                                "detalhes": item_desc.strip(),
                                "em_combate": item_combate,
                            }
                            api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                            st.rerun()
                        else:
                            st.error("Informe o nome da proteção.")

                elif tipo_item == "Munição":
                    m1, m2 = st.columns(2, gap="small")
                    item_cat_base = m1.selectbox("Categoria Base", CATEGORIAS_ITEM, key=f"in_mcat_{ficha_id}")
                    item_esp = m2.number_input("Espaços", min_value=0.0, max_value=20.0, value=1.0, step=0.5, key=f"in_mesp_{ficha_id}")

                    mun_mods = st.multiselect("Modificações", MODIFICACOES_MUNICAO, key=f"in_mmods_{ficha_id}")
                    cat_final = calcular_categoria_final(item_cat_base, len(mun_mods))
                    st.caption(f"Categoria Final: {cat_final}")

                    item_desc = st.text_input("Descrição (Opcional)", key=f"in_mdesc_{ficha_id}")
                    item_combate = st.checkbox("Ativar na coluna de Combate", value=False, key=f"in_mcomb_{ficha_id}")

                    if st.button("Adicionar Munição", type="primary", use_container_width=True, key=f"btn_add_mun_{ficha_id}"):
                        if item_nome.strip():
                            novo_item = {
                                "nome": item_nome.strip(),
                                "tipo_item": "Munição",
                                "melhoria": mun_mods,
                                "categoria": cat_final,
                                "espacos": item_esp,
                                "detalhes": item_desc.strip(),
                                "em_combate": item_combate,
                            }
                            api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                            st.rerun()
                        else:
                            st.error("Informe o nome da munição.")

                elif tipo_item == "Geral":
                    geral_tag = st.selectbox("Tag", TAGS_ITEM_GERAL, key=f"in_gtag_{ficha_id}")
                    g2, g3 = st.columns(2, gap="small")
                    item_cat_base = g2.selectbox("Categoria Base", CATEGORIAS_ITEM, key=f"in_gcat_{ficha_id}")
                    item_esp_base = g3.number_input("Espaços Base", min_value=0.0, max_value=20.0, value=1.0, step=0.5, key=f"in_gesp_{ficha_id}")

                    geral_mods = st.multiselect("Modificações", MODIFICACOES_GERAL, key=f"in_gmods_{ficha_id}")

                    cat_final = calcular_categoria_final(item_cat_base, len(geral_mods))
                    esp_final = max(0.0, item_esp_base - (1.0 if any(m.startswith("Discreto") for m in geral_mods) else 0.0))
                    st.caption(f"Categoria Final: {cat_final} | Espaço Final: {esp_final:g}")

                    geral_pericia = st.selectbox("Perícia Associada (Opcional)", ["Nenhuma"] + lista_pericias, key=f"in_gper_{ficha_id}")
                    item_desc = st.text_input("Descrição (Opcional)", key=f"in_gdesc_{ficha_id}")
                    item_combate = st.checkbox("Ativar na coluna de Combate", value=False, key=f"in_gcomb_{ficha_id}")

                    if st.button("Adicionar Item Geral", type="primary", use_container_width=True, key=f"btn_add_ger_{ficha_id}"):
                        if item_nome.strip():
                            novo_item = {
                                "nome": item_nome.strip(),
                                "tipo_item": "Geral",
                                "tag": geral_tag,
                                "melhoria": geral_mods,
                                "pericia_teste": "" if geral_pericia == "Nenhuma" else geral_pericia,
                                "categoria": cat_final,
                                "espacos": esp_final,
                                "detalhes": item_desc.strip(),
                                "em_combate": item_combate,
                            }
                            api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                            st.rerun()
                        else:
                            st.error("Informe o nome do item.")

                elif tipo_item == "Item Amaldiçoado":
                    ia_elem = st.selectbox("Elemento", ELEMENTOS_RITUAIS, key=f"in_iaelem_{ficha_id}")
                    ia2, ia3 = st.columns(2, gap="small")
                    item_cat = ia2.selectbox("Categoria", CATEGORIAS_ITEM, index=2, key=f"in_iacat_{ficha_id}")
                    item_esp = ia3.number_input("Espaços", min_value=0.0, max_value=20.0, value=1.0, step=0.5, key=f"in_iaesp_{ficha_id}")

                    ia_pericia = st.selectbox("Perícia Associada (Opcional)", ["Nenhuma"] + lista_pericias, key=f"in_iaper_{ficha_id}")
                    item_desc = st.text_input("Descrição (Opcional)", key=f"in_iadesc_{ficha_id}")
                    item_combate = st.checkbox("Ativar na coluna de Combate", value=False, key=f"in_iacomb_{ficha_id}")

                    if st.button("Adicionar Item Amaldiçoado", type="primary", use_container_width=True, key=f"btn_add_ia_{ficha_id}"):
                        if item_nome.strip():
                            novo_item = {
                                "nome": item_nome.strip(),
                                "tipo_item": "Item Amaldiçoado",
                                "elemento": ia_elem,
                                "pericia_teste": "" if ia_pericia == "Nenhuma" else ia_pericia,
                                "categoria": item_cat,
                                "espacos": item_esp,
                                "detalhes": item_desc.strip(),
                                "em_combate": item_combate,
                            }
                            api_patch(ficha_url, {"inventario": inventario_atual + [novo_item]})
                            st.rerun()
                        else:
                            st.error("Informe o nome do item amaldiçoado.")

    with col_dir:
        with st.container(border=True):
            alerta_carga = ""
            if carga_usada > carga_max * 2:
                alerta_carga = '<div class="rounded-3 px-3 py-2 mb-3 small fw-semibold" style="background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(248, 113, 113, 0.4); color: #f87171;">Acima do limite máximo de carga.</div>'
            elif carga_usada > carga_max:
                alerta_carga = '<div class="rounded-3 px-3 py-2 mb-3 small fw-semibold" style="background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(251, 191, 36, 0.4); color: #fbbf24;">Sobrecarregado (-5 Defesa/Perícias, -3m deslocamento).</div>'

            st.markdown(
                f"""
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Mochila do Agente</h4>
                    <span class="bs-pill-badge">CARGA: {carga_usada:g} / {carga_max} (MÁX {carga_max * 2})</span>
                </div>
                {alerta_carga}
                """,
                unsafe_allow_html=True,
            )

            if not inventario_atual:
                st.markdown(
                    """
                    <div class="rounded-4 p-4 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                        <div class="text-secondary">Nenhum item guardado no inventário ainda.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                with st.container(height=720, border=False):
                    for idx_item, item in enumerate(inventario_atual):
                        with st.container(border=True):
                            c_info, c_acao = st.columns([4.2, 1.5], vertical_alignment="center")
                            with c_info:
                                tipo_it = item.get("tipo_item", "Geral")
                                st.markdown(
                                    f"""
                                    <div class="mb-1">
                                        <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                            {tipo_it}
                                        </span>
                                        <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                            Cat {item.get('categoria', '0')} • {item.get('espacos', 1):g} esp.
                                        </span>
                                    </div>
                                    <div class="text-white fw-bold">{item['nome']}</div>
                                    """,
                                    unsafe_allow_html=True,
                                )

                                sub = []
                                mods_str = formatar_lista_mods(item.get("melhoria"))

                                if tipo_it == "Arma":
                                    if item.get("proficiencia"):
                                        sub.append(item["proficiencia"])
                                    if item.get("tipo_arma"):
                                        sub.append(item["tipo_arma"])
                                    if item.get("empunhadura"):
                                        sub.append(item["empunhadura"])
                                    if item.get("dano"):
                                        d_txt = f"Dano: {item['dano']}"
                                        if item.get("dano_secundario"):
                                            d_txt += f" (+{item['dano_secundario']})"
                                        if item.get("tipo_dano"):
                                            d_txt += f" [{item['tipo_dano']}]"
                                        sub.append(d_txt)
                                    if item.get("critico") or item.get("multiplicador"):
                                        sub.append(f"Crítico: {item.get('critico', '20')}/{item.get('multiplicador', 'x2')}")
                                    if item.get("alcance"):
                                        sub.append(f"Alcance: {item['alcance']}")
                                    if mods_str:
                                        sub.append(f"Melhorias: {mods_str}")
                                elif tipo_it == "Proteção":
                                    sub.append(f"Defesa: +{item.get('defesa_bonus', 0)}")
                                    if mods_str:
                                        sub.append(f"Melhorias: {mods_str}")
                                elif tipo_it == "Munição":
                                    if mods_str:
                                        sub.append(f"Melhorias: {mods_str}")
                                elif tipo_it == "Geral":
                                    if item.get("tag"):
                                        sub.append(f"Tag: {item['tag']}")
                                    if mods_str:
                                        sub.append(f"Melhorias: {mods_str}")
                                elif tipo_it == "Item Amaldiçoado":
                                    if item.get("elemento"):
                                        sub.append(f"Elemento: {item['elemento']}")

                                if item.get("detalhes"):
                                    sub.append(item["detalhes"])

                                if sub:
                                    st.caption(" | ".join(sub))

                            with c_acao:
                                st.checkbox(
                                    "Combate",
                                    value=bool(item.get("em_combate", False)),
                                    key=f"chk_comb_{ficha_id}_{idx_item}",
                                    on_change=alternar_item_combate,
                                    args=(ficha_id, inventario_atual, idx_item),
                                )
                                if st.button("Remover", key=f"del_inv_{ficha_id}_{idx_item}", type="secondary", use_container_width=True):
                                    filtrada = [it for i, it in enumerate(inventario_atual) if i != idx_item]
                                    api_patch(ficha_url, {"inventario": filtrada})
                                    st.rerun()