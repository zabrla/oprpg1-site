import streamlit as st
from dados import API_BASE, CATEGORIAS_HABILIDADE
from api_client import api_patch
from catalogo_habilidades import CATALOGO_HABILIDADES

GRUPOS_HABILIDADE = [
    "Combatente",
    "Especialista",
    "Ocultista",
    "Sobrevivente",
    "Geral",
    "Sangue",
    "Morte",
    "Conhecimento",
    "Energia",
    "Origem",
]

def salvar_trilha(ficha_id):
    ficha_url = f"{API_BASE}{ficha_id}/"
    api_patch(ficha_url, {"trilha": st.session_state[f"trilha_inp_{ficha_id}"]})

def renderizar_aba_habilidades(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"

    col_tit, col_trilha = st.columns([1.4, 1.6], vertical_alignment="center")
    with col_tit:
        st.markdown("#### Habilidades & Poderes")
    with col_trilha:
        st.text_input(
            "Trilha Escolhida",
            value=ficha.get("trilha", ""),
            placeholder="Trilha (Ex: Aniquilador, Investigador, Graduado...)",
            key=f"trilha_inp_{ficha_id}",
            label_visibility="collapsed",
            on_change=salvar_trilha,
            args=(ficha_id,),
        )

    chave_modo_hab = f"modo_hab_{ficha_id}"
    if chave_modo_hab not in st.session_state:
        st.session_state[chave_modo_hab] = None

    col_btn1, col_btn2 = st.columns(2, gap="small")
    with col_btn1:
        ativo_add = st.session_state[chave_modo_hab] == "adicionar"
        if st.button(
            "Adicionar do Catálogo",
            key=f"btn_abrir_add_hab_{ficha_id}",
            type="primary" if ativo_add else "secondary",
            use_container_width=True,
        ):
            st.session_state[chave_modo_hab] = None if ativo_add else "adicionar"
            st.rerun()

    with col_btn2:
        ativo_criar = st.session_state[chave_modo_hab] == "criar"
        if st.button(
            "Criar Personalizada",
            key=f"btn_abrir_criar_hab_{ficha_id}",
            type="primary" if ativo_criar else "secondary",
            use_container_width=True,
        ):
            st.session_state[chave_modo_hab] = None if ativo_criar else "criar"
            st.rerun()

    extras_salvos = ficha.get("habilidades_extras", [])

    if st.session_state[chave_modo_hab] == "adicionar":
        with st.container(border=True):
            c_head_cat, c_limpar = st.columns([4, 1], vertical_alignment="center")
            with c_head_cat:
                st.markdown("##### Catálogo Oficial de Habilidades e Poderes")
            with c_limpar:
                if st.button("Limpar Filtros", key=f"limpar_hab_{ficha_id}", type="secondary", use_container_width=True):
                    for cat_nome in CATEGORIAS_HABILIDADE:
                        st.session_state[f"flt_hab_cat_{ficha_id}_{cat_nome}"] = False
                    for grp_nome in GRUPOS_HABILIDADE:
                        st.session_state[f"flt_hab_grp_{ficha_id}_{grp_nome}"] = False
                    st.session_state[f"busca_hab_{ficha_id}"] = ""
                    st.rerun()

            busca_hab = st.text_input(
                "Buscar habilidade ou poder",
                placeholder="Buscar por nome ou descrição...",
                key=f"busca_hab_{ficha_id}",
                label_visibility="collapsed",
            ).strip().lower()

            st.caption("Categoria")
            cols_cat = st.columns(len(CATEGORIAS_HABILIDADE), gap="small")
            categorias_marcadas = []
            for idx_c, cat_nome in enumerate(CATEGORIAS_HABILIDADE):
                if cols_cat[idx_c].checkbox(cat_nome, value=False, key=f"flt_hab_cat_{ficha_id}_{cat_nome}"):
                    categorias_marcadas.append(cat_nome)

            st.caption("Classe / Elemento / Origem")
            cols_grp1 = st.columns(5, gap="small")
            cols_grp2 = st.columns(5, gap="small")
            grupos_marcados = []
            for idx_g, grp_nome in enumerate(GRUPOS_HABILIDADE):
                col_alvo = cols_grp1[idx_g] if idx_g < 5 else cols_grp2[idx_g - 5]
                if col_alvo.checkbox(grp_nome, value=False, key=f"flt_hab_grp_{ficha_id}_{grp_nome}"):
                    grupos_marcados.append(grp_nome)

            if not categorias_marcadas and not grupos_marcados and not busca_hab:
                st.info("Selecione um ou mais filtros acima ou digite um termo para pesquisar no catálogo.")
            else:
                habs_filtradas = [
                    h for h in CATALOGO_HABILIDADES
                    if (not categorias_marcadas or h["categoria"] in categorias_marcadas)
                    and (not grupos_marcados or h["grupo"] in grupos_marcados)
                    and (not busca_hab or busca_hab in h["nome"].lower() or busca_hab in h["desc"].lower())
                ]

                st.caption(f"{len(habs_filtradas)} resultado(s) encontrado(s)")

                if not habs_filtradas:
                    st.info("Nenhuma habilidade encontrada para os filtros selecionados.")
                else:
                    with st.container(height=360, border=False):
                        for idx_cat, hab_cat in enumerate(habs_filtradas):
                            with st.container(border=True):
                                ch1, ch2 = st.columns([5.2, 1.1], vertical_alignment="center")
                                with ch1:
                                    custo_badge = f" • {hab_cat['custo']}" if hab_cat.get("custo") else ""
                                    st.markdown(
                                        f"""
                                        <div class="mb-1">
                                            <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                                {hab_cat['categoria']}
                                            </span>
                                            <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                                {hab_cat['grupo']}{custo_badge}
                                            </span>
                                        </div>
                                        <div class="text-white fw-bold">{hab_cat['nome']}</div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                    st.caption(hab_cat["desc"])
                                with ch2:
                                    if st.button("Adicionar", key=f"hab_cat_add_{ficha_id}_{idx_cat}_{hab_cat['nome']}", type="primary", use_container_width=True):
                                        nova_hab = {
                                            "nome": hab_cat["nome"],
                                            "categoria": hab_cat["categoria"],
                                            "custo": hab_cat.get("custo", ""),
                                            "desc": hab_cat["desc"],
                                        }
                                        api_patch(ficha_url, {"habilidades_extras": extras_salvos + [nova_hab]})
                                        st.rerun()

    elif st.session_state[chave_modo_hab] == "criar":
        with st.container(border=True):
            st.markdown("##### Criar Habilidade ou Poder Personalizado")
            with st.form(key=f"form_hab_{ficha_id}", clear_on_submit=True, border=False):
                c_h1, c_h2 = st.columns([2, 1])
                hab_nome = c_h1.text_input("Nome da Habilidade / Poder")
                hab_cat = c_h2.selectbox("Categoria", CATEGORIAS_HABILIDADE)
                hab_custo = st.text_input("Custo / Pré-requisito (Opcional)", placeholder="Ex: 2 PE, Ação Padrão, Pré-req: Int 2")
                hab_desc = st.text_area("Descrição", height=80)

                if st.form_submit_button("Salvar Habilidade na Ficha", type="primary", use_container_width=True):
                    if hab_nome.strip():
                        novo_item_hab = {
                            "nome": hab_nome.strip(),
                            "categoria": hab_cat,
                            "custo": hab_custo.strip(),
                            "desc": hab_desc.strip(),
                        }
                        api_patch(ficha_url, {"habilidades_extras": extras_salvos + [novo_item_hab]})
                        st.session_state[chave_modo_hab] = None
                        st.rerun()
                    else:
                        st.error("Informe o nome da habilidade.")

    st.write("")

    todas_categorizadas = {cat: [] for cat in CATEGORIAS_HABILIDADE}

    if ficha.get("origem_poder"):
        todas_categorizadas["Poder de Origem"].append({
            "nome": f"{ficha['origem_poder']} ({ficha.get('origem', '')})",
            "custo": "",
            "desc": ficha.get("origem_poder_desc", ""),
            "fixa": True,
        })

    for hc in ficha.get("classe_habilidades", []):
        todas_categorizadas["Habilidade de Classe"].append({
            "nome": f"{hc['nome']} ({ficha.get('classe', '')})",
            "custo": "",
            "desc": hc.get("desc", ""),
            "fixa": True,
        })

    for idx_ex, ex in enumerate(extras_salvos):
        cat_ex = ex.get("categoria", "Outros")
        if cat_ex not in todas_categorizadas:
            cat_ex = "Outros"
        todas_categorizadas[cat_ex].append({
            "nome": ex.get("nome", ""),
            "custo": ex.get("custo", ""),
            "desc": ex.get("desc", ""),
            "fixa": False,
            "idx_extra": idx_ex,
        })

    alguma_exibida = False
    for categoria, lista_habs in todas_categorizadas.items():
        if not lista_habs:
            continue
        alguma_exibida = True
        st.markdown(f"##### {categoria}")
        for h in lista_habs:
            with st.container(border=True):
                ch_info, ch_del = st.columns([5.5, 1.0], vertical_alignment="center")
                with ch_info:
                    titulo_h = f"**{h['nome']}**"
                    if h.get("custo"):
                        titulo_h += f" — `{h['custo']}`"
                    st.markdown(titulo_h)
                    if h.get("desc"):
                        st.write(h["desc"])
                with ch_del:
                    if not h.get("fixa", False):
                        if st.button("Remover", key=f"del_hab_{ficha_id}_{h['idx_extra']}", type="secondary", use_container_width=True):
                            filtrada = [item for i, item in enumerate(extras_salvos) if i != h["idx_extra"]]
                            api_patch(ficha_url, {"habilidades_extras": filtrada})
                            st.rerun()

    if not alguma_exibida:
        st.caption("Nenhuma habilidade registrada.")