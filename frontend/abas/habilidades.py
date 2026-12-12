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

FONTES_HABILIDADE = [
    "Livro Básico",
    "Sobrevivendo ao Horror (SaH)",
]

def salvar_trilha(ficha_id):
    ficha_url = f"{API_BASE}{ficha_id}/"
    api_patch(ficha_url, {"trilha": st.session_state[f"trilha_inp_{ficha_id}"]})

def renderizar_aba_habilidades(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"

    st.subheader("Habilidades & Poderes")

    st.text_input(
        "Trilha Escolhida",
        value=ficha.get("trilha", ""),
        placeholder="Ex: Aniquilador, Investigador, Graduado, Durão...",
        key=f"trilha_inp_{ficha_id}",
        on_change=salvar_trilha,
        args=(ficha_id,)
    )

    chave_modo_hab = f"modo_hab_{ficha_id}"
    if chave_modo_hab not in st.session_state:
        st.session_state[chave_modo_hab] = None

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        ativo_add = st.session_state[chave_modo_hab] == "adicionar"
        if st.button(
            "+ Adicionar Habilidade",
            key=f"btn_abrir_add_hab_{ficha_id}",
            type="primary" if ativo_add else "secondary",
            use_container_width=True
        ):
            st.session_state[chave_modo_hab] = None if ativo_add else "adicionar"
            st.rerun()

    with col_btn2:
        ativo_criar = st.session_state[chave_modo_hab] == "criar"
        if st.button(
            "+ Criar Habilidade",
            key=f"btn_abrir_criar_hab_{ficha_id}",
            type="primary" if ativo_criar else "secondary",
            use_container_width=True
        ):
            st.session_state[chave_modo_hab] = None if ativo_criar else "criar"
            st.rerun()

    extras_salvos = ficha.get("habilidades_extras", [])

    if st.session_state[chave_modo_hab] == "adicionar":
        with st.container(border=True):
            st.markdown("#### Catálogo Oficial de Habilidades e Poderes")

            st.markdown("**Filtrar por Categoria:**")
            cols_cat1 = st.columns(5)
            cols_cat2 = st.columns(5)
            categorias_marcadas = []
            for idx_c, cat_nome in enumerate(CATEGORIAS_HABILIDADE):
                col_c = cols_cat1[idx_c] if idx_c < 5 else cols_cat2[idx_c - 5]
                if col_c.checkbox(cat_nome, value=False, key=f"flt_hab_cat_{ficha_id}_{cat_nome}"):
                    categorias_marcadas.append(cat_nome)

            st.markdown("**Filtrar por Classe / Elemento / Origem:**")
            cols_grp1 = st.columns(5)
            cols_grp2 = st.columns(5)
            grupos_marcados = []
            for idx_g, grp_nome in enumerate(GRUPOS_HABILIDADE):
                col_alvo = cols_grp1[idx_g] if idx_g < 5 else cols_grp2[idx_g - 5]
                if col_alvo.checkbox(grp_nome, value=False, key=f"flt_hab_grp_{ficha_id}_{grp_nome}"):
                    grupos_marcados.append(grp_nome)

            st.markdown("**Filtrar por Livro / Fonte:**")
            cols_src = st.columns(2)
            fontes_marcadas = []
            for idx_s, src_nome in enumerate(FONTES_HABILIDADE):
                if cols_src[idx_s].checkbox(src_nome, value=False, key=f"flt_hab_src_{ficha_id}_{src_nome}"):
                    fontes_marcadas.append(src_nome)

            busca_hab = st.text_input(
                "Buscar habilidade ou poder por nome",
                placeholder="Digite o nome da habilidade ou poder...",
                key=f"busca_hab_{ficha_id}"
            ).strip().lower()

            if not categorias_marcadas and not grupos_marcados and not fontes_marcadas and not busca_hab:
                st.info("Marque um ou mais filtros acima ou digite um nome para buscar no catálogo.")
            else:
                habs_filtradas = [
                    h for h in CATALOGO_HABILIDADES
                    if (not categorias_marcadas or h["categoria"] in categorias_marcadas)
                    and (not grupos_marcados or h["grupo"] in grupos_marcados)
                    and (not fontes_marcadas or h.get("fonte") in fontes_marcadas)
                    and (not busca_hab or busca_hab in h["nome"].lower())
                ]

                st.caption(f"Exibindo {len(habs_filtradas)} habilidade(s)")

                if not habs_filtradas:
                    st.info("Nenhuma habilidade encontrada para os filtros selecionados.")
                else:
                    for idx_cat, hab_cat in enumerate(habs_filtradas):
                        with st.container(border=True):
                            ch1, ch2 = st.columns([5.5, 0.8])
                            with ch1:
                                titulo_cat = f"**{hab_cat['nome']}** `{hab_cat['categoria']}` | `{hab_cat['grupo']}` | `{hab_cat['fonte']}`"
                                if hab_cat.get("custo"):
                                    titulo_cat += f" — `{hab_cat['custo']}`"
                                st.markdown(titulo_cat)
                                st.write(hab_cat["desc"])
                            with ch2:
                                if st.button("+", key=f"hab_cat_add_{ficha_id}_{idx_cat}_{hab_cat['nome']}", type="primary", use_container_width=True):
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
            st.markdown("#### Criar Habilidade ou Poder Personalizado")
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

    st.divider()

    todas_categorizadas = {cat: [] for cat in CATEGORIAS_HABILIDADE}

    if ficha.get("origem_poder"):
        todas_categorizadas["Poder de Origem"].append({
            "nome": f"{ficha['origem_poder']} ({ficha.get('origem', '')})",
            "custo": "",
            "desc": ficha.get("origem_poder_desc", ""),
            "fixa": True
        })

    for hc in ficha.get("classe_habilidades", []):
        todas_categorizadas["Habilidade de Classe"].append({
            "nome": f"{hc['nome']} ({ficha.get('classe', '')})",
            "custo": "",
            "desc": hc.get("desc", ""),
            "fixa": True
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
            "idx_extra": idx_ex
        })

    alguma_exibida = False
    for categoria, lista_habs in todas_categorizadas.items():
        if not lista_habs:
            continue
        alguma_exibida = True
        st.markdown(f"#### {categoria}")
        for h in lista_habs:
            with st.container(border=True):
                ch_info, ch_del = st.columns([6, 0.5])
                with ch_info:
                    titulo_h = f"**{h['nome']}**"
                    if h.get("custo"):
                        titulo_h += f" — `{h['custo']}`"
                    st.markdown(titulo_h)
                    if h.get("desc"):
                        st.write(h["desc"])
                with ch_del:
                    if not h.get("fixa", False):
                        if st.button("🗑️", key=f"del_hab_{ficha_id}_{h['idx_extra']}", help="Remover habilidade"):
                            filtrada = [item for i, item in enumerate(extras_salvos) if i != h["idx_extra"]]
                            api_patch(ficha_url, {"habilidades_extras": filtrada})
                            st.rerun()

    if not alguma_exibida:
        st.caption("Nenhuma habilidade registrada.")