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

def renderizar_aba_habilidades(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"
    extras_salvos = ficha.get("habilidades_extras", [])

    col_esq, col_dir = st.columns([1.05, 1.35], gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown(
                """
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Gerenciar Habilidades</h4>
                    <span class="bs-pill-badge">CATÁLOGO &amp; CRIAÇÃO</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            chave_modo_hab = f"modo_hab_{ficha_id}"
            if chave_modo_hab not in st.session_state:
                st.session_state[chave_modo_hab] = "adicionar"

            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button(
                    "Buscar no Catálogo",
                    key=f"btn_abrir_add_hab_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_hab] == "adicionar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_hab] = "adicionar"
                    st.rerun()
            with b2:
                if st.button(
                    "Criar Personalizada",
                    key=f"btn_abrir_criar_hab_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_hab] == "criar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_hab] = "criar"
                    st.rerun()

            st.write("")

            if st.session_state[chave_modo_hab] == "adicionar":
                chave_cats = f"sel_hab_cats_{ficha_id}"
                chave_grps = f"sel_hab_grps_{ficha_id}"
                if chave_cats not in st.session_state:
                    st.session_state[chave_cats] = []
                if chave_grps not in st.session_state:
                    st.session_state[chave_grps] = []

                c_busca, c_limpar = st.columns([3.2, 1.3], vertical_alignment="center")
                with c_busca:
                    busca_hab = st.text_input(
                        "Buscar habilidade",
                        placeholder="Nome ou efeito...",
                        key=f"busca_hab_{ficha_id}",
                        label_visibility="collapsed",
                    ).strip().lower()
                with c_limpar:
                    if st.button("Limpar", key=f"limpar_hab_{ficha_id}", type="secondary", use_container_width=True):
                        st.session_state[chave_cats] = []
                        st.session_state[chave_grps] = []
                        st.session_state[f"busca_hab_{ficha_id}"] = ""
                        st.rerun()

                st.caption("Categoria")
                for i in range(0, len(CATEGORIAS_HABILIDADE), 2):
                    cols_cat = st.columns(2, gap="small")
                    for col_c, cat_nome in zip(cols_cat, CATEGORIAS_HABILIDADE[i:i + 2]):
                        ativo = cat_nome in st.session_state[chave_cats]
                        if col_c.button(
                            cat_nome,
                            key=f"pill_hab_cat_{ficha_id}_{cat_nome}",
                            type="primary" if ativo else "secondary",
                            use_container_width=True,
                        ):
                            if ativo:
                                st.session_state[chave_cats].remove(cat_nome)
                            else:
                                st.session_state[chave_cats].append(cat_nome)
                            st.rerun()

                st.caption("Classe / Elemento / Origem")
                for i in range(0, len(GRUPOS_HABILIDADE), 3):
                    cols_grp = st.columns(3, gap="small")
                    for col_g, grp_nome in zip(cols_grp, GRUPOS_HABILIDADE[i:i + 3]):
                        ativo = grp_nome in st.session_state[chave_grps]
                        if col_g.button(
                            grp_nome,
                            key=f"pill_hab_grp_{ficha_id}_{grp_nome}",
                            type="primary" if ativo else "secondary",
                            use_container_width=True,
                        ):
                            if ativo:
                                st.session_state[chave_grps].remove(grp_nome)
                            else:
                                st.session_state[chave_grps].append(grp_nome)
                            st.rerun()

                categorias_marcadas = st.session_state[chave_cats]
                grupos_marcados = st.session_state[chave_grps]

                st.write("")

                if not categorias_marcadas and not grupos_marcados and not busca_hab:
                    st.markdown(
                        """
                        <div class="rounded-4 p-3 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                            <div class="text-secondary small">Selecione um filtro acima ou digite na busca para listar as habilidades do catálogo.</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    habs_filtradas = [
                        h for h in CATALOGO_HABILIDADES
                        if (not categorias_marcadas or h["categoria"] in categorias_marcadas)
                        and (not grupos_marcados or h["grupo"] in grupos_marcados)
                        and (not busca_hab or busca_hab in h["nome"].lower() or busca_hab in h["desc"].lower())
                    ]

                    st.caption(f"{len(habs_filtradas)} resultado(s)")

                    if not habs_filtradas:
                        st.info("Nenhuma habilidade encontrada.")
                    else:
                        with st.container(height=360, border=False):
                            for idx_cat, hab_cat in enumerate(habs_filtradas):
                                with st.container(border=True):
                                    custo_badge = f" • {hab_cat['custo']}" if hab_cat.get("custo") else ""
                                    st.markdown(
                                        f"""
                                        <div class="mb-2">
                                            <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                                {hab_cat['categoria']}
                                            </span>
                                            <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                                {hab_cat['grupo']}{custo_badge}
                                            </span>
                                        </div>
                                        <div class="text-white fw-bold mb-1">{hab_cat['nome']}</div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                    st.caption(hab_cat["desc"])
                                    if st.button("Adicionar à Ficha", key=f"hab_cat_add_{ficha_id}_{idx_cat}_{hab_cat['nome']}", type="primary", use_container_width=True):
                                        nova_hab = {
                                            "nome": hab_cat["nome"],
                                            "categoria": hab_cat["categoria"],
                                            "custo": hab_cat.get("custo", ""),
                                            "desc": hab_cat["desc"],
                                        }
                                        api_patch(ficha_url, {"habilidades_extras": extras_salvos + [nova_hab]})
                                        st.rerun()

            else:
                with st.form(key=f"form_hab_{ficha_id}", clear_on_submit=True, border=False):
                    hab_nome = st.text_input("Nome da Habilidade / Poder")
                    hab_cat = st.selectbox("Categoria", CATEGORIAS_HABILIDADE)
                    hab_custo = st.text_input("Custo / Pré-requisito (Opcional)", placeholder="Ex: 2 PE, Ação Padrão")
                    hab_desc = st.text_area("Descrição", height=110)

                    if st.form_submit_button("Salvar na Ficha", type="primary", use_container_width=True):
                        if hab_nome.strip():
                            novo_item_hab = {
                                "nome": hab_nome.strip(),
                                "categoria": hab_cat,
                                "custo": hab_custo.strip(),
                                "desc": hab_desc.strip(),
                            }
                            api_patch(ficha_url, {"habilidades_extras": extras_salvos + [novo_item_hab]})
                            st.rerun()
                        else:
                            st.error("Informe o nome da habilidade.")

    with col_dir:
        with st.container(border=True):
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

            total_habs = sum(len(v) for v in todas_categorizadas.values())

            st.markdown(
                f"""
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Habilidades do Agente</h4>
                    <span class="bs-pill-badge">{total_habs} REGISTRADA(S)</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if total_habs == 0:
                st.markdown(
                    """
                    <div class="rounded-4 p-4 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                        <div class="text-secondary">Nenhuma habilidade registrada nesta ficha ainda.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                with st.container(height=620, border=False):
                    for categoria, lista_habs in todas_categorizadas.items():
                        if not lista_habs:
                            continue
                        st.markdown(
                            f"""
                            <div class="text-uppercase fw-bold small mb-2 mt-1" style="color: #c084fc; letter-spacing: 0.05em;">
                                {categoria}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        for h in lista_habs:
                            with st.container(border=True):
                                ch_info, ch_del = st.columns([4.5, 1.2], vertical_alignment="center")
                                with ch_info:
                                    custo_str = f" • {h['custo']}" if h.get("custo") else ""
                                    st.markdown(f"**{h['nome']}**{custo_str}")
                                with ch_del:
                                    if not h.get("fixa", False):
                                        if st.button("Remover", key=f"del_hab_{ficha_id}_{h['idx_extra']}", type="secondary", use_container_width=True):
                                            filtrada = [item for i, item in enumerate(extras_salvos) if i != h["idx_extra"]]
                                            api_patch(ficha_url, {"habilidades_extras": filtrada})
                                            st.rerun()
                                if h.get("desc"):
                                    st.caption(h["desc"])