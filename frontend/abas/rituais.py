import streamlit as st
from dados import API_BASE, ELEMENTOS_RITUAIS, CIRCULOS_RITUAIS
from api_client import api_patch
from catalogo_rituais import CATALOGO_RITUAIS

def renderizar_aba_rituais(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"
    rituais_salvos = ficha.get("rituais", [])

    col_esq, col_dir = st.columns([1.05, 1.35], gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Grimório &amp; Catálogo</h4>
                    <span class="bs-pill-badge">DT RITUAIS: {ficha.get("dt_rituais", 12)}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            chave_modo_rit = f"modo_rit_{ficha_id}"
            if chave_modo_rit not in st.session_state:
                st.session_state[chave_modo_rit] = "adicionar"

            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button(
                    "Buscar no Catálogo",
                    key=f"btn_abrir_add_rit_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_rit] == "adicionar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_rit] = "adicionar"
                    st.rerun()
            with b2:
                if st.button(
                    "Criar Personalizado",
                    key=f"btn_abrir_criar_rit_{ficha_id}",
                    type="primary" if st.session_state[chave_modo_rit] == "criar" else "secondary",
                    use_container_width=True,
                ):
                    st.session_state[chave_modo_rit] = "criar"
                    st.rerun()

            st.write("")

            if st.session_state[chave_modo_rit] == "adicionar":
                chave_elems = f"sel_rit_elems_{ficha_id}"
                chave_circs = f"sel_rit_circs_{ficha_id}"
                if chave_elems not in st.session_state:
                    st.session_state[chave_elems] = []
                if chave_circs not in st.session_state:
                    st.session_state[chave_circs] = []

                c_busca, c_limpar = st.columns([3.2, 1.3], vertical_alignment="center")
                with c_busca:
                    busca_rit = st.text_input(
                        "Buscar ritual",
                        placeholder="Nome ou efeito...",
                        key=f"busca_rit_{ficha_id}",
                        label_visibility="collapsed",
                    ).strip().lower()
                with c_limpar:
                    if st.button("Limpar", key=f"limpar_rit_{ficha_id}", type="secondary", use_container_width=True):
                        st.session_state[chave_elems] = []
                        st.session_state[chave_circs] = []
                        st.session_state[f"busca_rit_{ficha_id}"] = ""
                        st.rerun()

                st.caption("Elemento")
                for i in range(0, len(ELEMENTOS_RITUAIS), 3):
                    cols_e = st.columns(3, gap="small")
                    for col_e, elem_nome in zip(cols_e, ELEMENTOS_RITUAIS[i:i + 3]):
                        ativo = elem_nome in st.session_state[chave_elems]
                        if col_e.button(
                            elem_nome,
                            key=f"pill_rit_elem_{ficha_id}_{elem_nome}",
                            type="primary" if ativo else "secondary",
                            use_container_width=True,
                        ):
                            if ativo:
                                st.session_state[chave_elems].remove(elem_nome)
                            else:
                                st.session_state[chave_elems].append(elem_nome)
                            st.rerun()

                st.caption("Círculo")
                for i in range(0, len(CIRCULOS_RITUAIS), 2):
                    cols_c = st.columns(2, gap="small")
                    for col_c, circ_nome in zip(cols_c, CIRCULOS_RITUAIS[i:i + 2]):
                        ativo = circ_nome in st.session_state[chave_circs]
                        if col_c.button(
                            circ_nome,
                            key=f"pill_rit_circ_{ficha_id}_{circ_nome}",
                            type="primary" if ativo else "secondary",
                            use_container_width=True,
                        ):
                            if ativo:
                                st.session_state[chave_circs].remove(circ_nome)
                            else:
                                st.session_state[chave_circs].append(circ_nome)
                            st.rerun()

                elementos_marcados = st.session_state[chave_elems]
                circulos_marcados = st.session_state[chave_circs]

                st.write("")

                if not elementos_marcados and not circulos_marcados and not busca_rit:
                    st.markdown(
                        """
                        <div class="rounded-4 p-3 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                            <div class="text-secondary small">Selecione um elemento/círculo acima ou digite na busca para listar os rituais.</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    rituais_filtrados = [
                        r for r in CATALOGO_RITUAIS
                        if (not elementos_marcados or r["elemento"] in elementos_marcados)
                        and (not circulos_marcados or r["circulo"] in circulos_marcados)
                        and (not busca_rit or busca_rit in r["nome"].lower() or busca_rit in r["desc"].lower())
                    ]

                    st.caption(f"{len(rituais_filtrados)} ritual(is)")

                    if not rituais_filtrados:
                        st.info("Nenhum ritual encontrado.")
                    else:
                        with st.container(height=360, border=False):
                            for idx_cat, rit_cat in enumerate(rituais_filtrados):
                                with st.container(border=True):
                                    st.markdown(
                                        f"""
                                        <div class="mb-2">
                                            <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                                {rit_cat['elemento']}
                                            </span>
                                            <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                                {rit_cat['circulo']}
                                            </span>
                                        </div>
                                        <div class="text-white fw-bold mb-1">{rit_cat['nome']}</div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                    meta_cat = (
                                        f"Execução: {rit_cat['execucao']} | "
                                        f"Alcance: {rit_cat['alcance']} | "
                                        f"Alvo: {rit_cat['alvo']} | "
                                        f"Duração: {rit_cat['duracao']} | "
                                        f"Resistência: {rit_cat['resistencia']}"
                                    )
                                    st.caption(meta_cat)
                                    st.caption(rit_cat["desc"])
                                    if st.button("Aprender Ritual", key=f"rit_cat_add_{ficha_id}_{idx_cat}_{rit_cat['nome']}", type="primary", use_container_width=True):
                                        novo_rit = dict(rit_cat)
                                        api_patch(ficha_url, {"rituais": rituais_salvos + [novo_rit]})
                                        st.rerun()

            else:
                with st.form(key=f"form_ritual_{ficha_id}", clear_on_submit=True, border=False):
                    rit_nome = st.text_input("Nome do Ritual", placeholder="Ex: Decadência")
                    c_el, c_ci = st.columns(2, gap="small")
                    rit_elem = c_el.selectbox("Elemento", ELEMENTOS_RITUAIS)
                    rit_circ = c_ci.selectbox("Círculo", CIRCULOS_RITUAIS)

                    c_ex, c_al = st.columns(2, gap="small")
                    rit_exec = c_ex.text_input("Execução", placeholder="Padrão")
                    rit_alc = c_al.text_input("Alcance", placeholder="Curto / Toque")

                    c_av, c_du = st.columns(2, gap="small")
                    rit_alvo = c_av.text_input("Alvo / Área", placeholder="1 ser")
                    rit_dur = c_du.text_input("Duração", placeholder="Instantânea / Cena")

                    rit_res = st.text_input("Resistência / Custo PE", placeholder="Ex: Fortitude reduz à metade")
                    rit_desc = st.text_area("Efeito, Discente e Verdadeiro", height=90)

                    if st.form_submit_button("Salvar Ritual na Ficha", type="primary", use_container_width=True):
                        if rit_nome.strip():
                            novo_ritual = {
                                "nome": rit_nome.strip(),
                                "elemento": rit_elem,
                                "circulo": rit_circ,
                                "execucao": rit_exec.strip(),
                                "alcance": rit_alc.strip(),
                                "alvo": rit_alvo.strip(),
                                "duracao": rit_dur.strip(),
                                "resistencia": rit_res.strip(),
                                "desc": rit_desc.strip(),
                            }
                            api_patch(ficha_url, {"rituais": rituais_salvos + [novo_ritual]})
                            st.rerun()
                        else:
                            st.error("Informe o nome do ritual.")

    with col_dir:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Rituais Aprendidos</h4>
                    <span class="bs-pill-badge">{len(rituais_salvos)} RITUAL(IS)</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if not rituais_salvos:
                st.markdown(
                    """
                    <div class="rounded-4 p-4 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                        <div class="text-secondary">Nenhum ritual aprendido nesta ficha ainda.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                with st.container(height=620, border=False):
                    for elem in ELEMENTOS_RITUAIS:
                        do_elemento = [(i, r) for i, r in enumerate(rituais_salvos) if r.get("elemento") == elem]
                        if not do_elemento:
                            continue
                        st.markdown(
                            f"""
                            <div class="text-uppercase fw-bold small mb-2 mt-1" style="color: #c084fc; letter-spacing: 0.05em;">
                                {elem}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        for idx_r, rit in do_elemento:
                            with st.container(border=True):
                                cr_info, cr_del = st.columns([4.5, 1.2], vertical_alignment="center")
                                with cr_info:
                                    st.markdown(f"**{rit['nome']}** `{rit.get('circulo', '1º Círculo')}`")
                                with cr_del:
                                    if st.button("Remover", key=f"del_rit_{ficha_id}_{idx_r}", type="secondary", use_container_width=True):
                                        filtrados = [item for i, item in enumerate(rituais_salvos) if i != idx_r]
                                        api_patch(ficha_url, {"rituais": filtrados})
                                        st.rerun()
                                meta = []
                                if rit.get("execucao"):
                                    meta.append(f"Execução: {rit['execucao']}")
                                if rit.get("alcance"):
                                    meta.append(f"Alcance: {rit['alcance']}")
                                if rit.get("alvo"):
                                    meta.append(f"Alvo: {rit['alvo']}")
                                if rit.get("duracao"):
                                    meta.append(f"Duração: {rit['duracao']}")
                                if rit.get("resistencia"):
                                    meta.append(f"Resistência: {rit['resistencia']}")
                                if meta:
                                    st.caption(" | ".join(meta))
                                if rit.get("desc"):
                                    st.caption(rit["desc"])