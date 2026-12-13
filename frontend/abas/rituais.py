import streamlit as st
from dados import API_BASE, ELEMENTOS_RITUAIS, CIRCULOS_RITUAIS
from api_client import api_patch
from catalogo_rituais import CATALOGO_RITUAIS

def renderizar_aba_rituais(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"

    col_r_tit, col_r_dt = st.columns([4, 1], vertical_alignment="center")
    with col_r_tit:
        st.markdown("#### Rituais")
    with col_r_dt:
        st.markdown(
            f"""
            <div style="text-align: center; border-radius: 14px; padding: 0.45rem 0.75rem; background: rgba(11, 8, 18, 0.8); border: 1px solid rgba(168,85,247,0.3);">
                <div class="text-secondary fw-bold" style="font-size: 0.68rem;">DT RITUAIS</div>
                <div class="text-white fw-bold" style="font-size: 1.35rem; line-height: 1.15;">{ficha.get("dt_rituais", 12)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    chave_modo_rit = f"modo_rit_{ficha_id}"
    if chave_modo_rit not in st.session_state:
        st.session_state[chave_modo_rit] = None

    col_btn1, col_btn2 = st.columns(2, gap="small")
    with col_btn1:
        ativo_add = st.session_state[chave_modo_rit] == "adicionar"
        if st.button(
            "Adicionar do Catálogo",
            key=f"btn_abrir_add_rit_{ficha_id}",
            type="primary" if ativo_add else "secondary",
            use_container_width=True,
        ):
            st.session_state[chave_modo_rit] = None if ativo_add else "adicionar"
            st.rerun()

    with col_btn2:
        ativo_criar = st.session_state[chave_modo_rit] == "criar"
        if st.button(
            "Criar Personalizado",
            key=f"btn_abrir_criar_rit_{ficha_id}",
            type="primary" if ativo_criar else "secondary",
            use_container_width=True,
        ):
            st.session_state[chave_modo_rit] = None if ativo_criar else "criar"
            st.rerun()

    rituais_salvos = ficha.get("rituais", [])

    if st.session_state[chave_modo_rit] == "adicionar":
        with st.container(border=True):
            c_head_rit, c_limpar_rit = st.columns([4, 1], vertical_alignment="center")
            with c_head_rit:
                st.markdown("##### Catálogo Oficial de Rituais")
            with c_limpar_rit:
                if st.button("Limpar Filtros", key=f"limpar_rit_{ficha_id}", type="secondary", use_container_width=True):
                    for elem_nome in ELEMENTOS_RITUAIS:
                        st.session_state[f"flt_rit_elem_{ficha_id}_{elem_nome}"] = False
                    for circ_nome in CIRCULOS_RITUAIS:
                        st.session_state[f"flt_rit_circ_{ficha_id}_{circ_nome}"] = False
                    st.session_state[f"busca_rit_{ficha_id}"] = ""
                    st.rerun()

            busca_rit = st.text_input(
                "Buscar ritual por nome",
                placeholder="Buscar por nome ou efeito...",
                key=f"busca_rit_{ficha_id}",
                label_visibility="collapsed",
            ).strip().lower()

            st.caption("Elemento")
            cols_elem = st.columns(len(ELEMENTOS_RITUAIS), gap="small")
            elementos_marcados = []
            for idx_e, elem_nome in enumerate(ELEMENTOS_RITUAIS):
                if cols_elem[idx_e].checkbox(elem_nome, value=False, key=f"flt_rit_elem_{ficha_id}_{elem_nome}"):
                    elementos_marcados.append(elem_nome)

            st.caption("Círculo")
            cols_circ = st.columns(len(CIRCULOS_RITUAIS), gap="small")
            circulos_marcados = []
            for idx_c, circ_nome in enumerate(CIRCULOS_RITUAIS):
                if cols_circ[idx_c].checkbox(circ_nome, value=False, key=f"flt_rit_circ_{ficha_id}_{circ_nome}"):
                    circulos_marcados.append(circ_nome)

            if not elementos_marcados and not circulos_marcados and not busca_rit:
                st.info("Selecione um ou mais elementos/círculos acima ou digite um nome para buscar no catálogo.")
            else:
                rituais_filtrados = [
                    r for r in CATALOGO_RITUAIS
                    if (not elementos_marcados or r["elemento"] in elementos_marcados)
                    and (not circulos_marcados or r["circulo"] in circulos_marcados)
                    and (not busca_rit or busca_rit in r["nome"].lower() or busca_rit in r["desc"].lower())
                ]

                st.caption(f"{len(rituais_filtrados)} ritual(is) encontrado(s)")

                if not rituais_filtrados:
                    st.info("Nenhum ritual encontrado para os filtros selecionados.")
                else:
                    with st.container(height=360, border=False):
                        for idx_cat, rit_cat in enumerate(rituais_filtrados):
                            with st.container(border=True):
                                cr1, cr2 = st.columns([5.2, 1.1], vertical_alignment="center")
                                with cr1:
                                    st.markdown(
                                        f"""
                                        <div class="mb-1">
                                            <span class="badge rounded-pill me-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                                {rit_cat['elemento']}
                                            </span>
                                            <span class="badge rounded-pill" style="background: rgba(255,255,255,0.06); border:1px solid rgba(168,85,247,0.22); color:#cbd5e1;">
                                                {rit_cat['circulo']}
                                            </span>
                                        </div>
                                        <div class="text-white fw-bold">{rit_cat['nome']}</div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                    meta_cat = (
                                        f"**Execução:** {rit_cat['execucao']} | "
                                        f"**Alcance:** {rit_cat['alcance']} | "
                                        f"**Alvo:** {rit_cat['alvo']} | "
                                        f"**Duração:** {rit_cat['duracao']} | "
                                        f"**Resistência/Custo:** {rit_cat['resistencia']}"
                                    )
                                    st.caption(meta_cat)
                                    st.write(rit_cat["desc"])
                                with cr2:
                                    if st.button("Adicionar", key=f"rit_cat_add_{ficha_id}_{idx_cat}_{rit_cat['nome']}", type="primary", use_container_width=True):
                                        novo_rit = dict(rit_cat)
                                        api_patch(ficha_url, {"rituais": rituais_salvos + [novo_rit]})
                                        st.rerun()

    elif st.session_state[chave_modo_rit] == "criar":
        with st.container(border=True):
            st.markdown("##### Criar Ritual Personalizado")
            with st.form(key=f"form_ritual_{ficha_id}", clear_on_submit=True, border=False):
                r1, r2, r3 = st.columns([2, 1.2, 1])
                rit_nome = r1.text_input("Nome do Ritual", placeholder="Ex: Ritual Personalizado")
                rit_elem = r2.selectbox("Elemento", ELEMENTOS_RITUAIS)
                rit_circ = r3.selectbox("Círculo", CIRCULOS_RITUAIS)

                r4, r5, r6, r7 = st.columns(4)
                rit_exec = r4.text_input("Execução", placeholder="Padrão")
                rit_alc = r5.text_input("Alcance", placeholder="Curto / Toque")
                rit_alvo = r6.text_input("Alvo / Área", placeholder="1 ser")
                rit_dur = r7.text_input("Duração", placeholder="Instantânea / Cena")

                rit_res = st.text_input("Resistência / Custo PE", placeholder="Ex: Fortitude reduz à metade | 1 PE")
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
                        st.session_state[chave_modo_rit] = None
                        st.rerun()
                    else:
                        st.error("Informe o nome do ritual.")

    st.write("")

    if not rituais_salvos:
        st.caption("Nenhum ritual aprendido.")
    else:
        for elem in ELEMENTOS_RITUAIS:
            do_elemento = [(i, r) for i, r in enumerate(rituais_salvos) if r.get("elemento") == elem]
            if not do_elemento:
                continue
            st.markdown(f"##### {elem}")
            for idx_r, rit in do_elemento:
                with st.container(border=True):
                    cr_info, cr_del = st.columns([5.5, 1.0], vertical_alignment="center")
                    with cr_info:
                        st.markdown(f"**{rit['nome']}** `{rit.get('circulo', '1º Círculo')}`")
                        meta = []
                        if rit.get("execucao"):
                            meta.append(f"**Execução:** {rit['execucao']}")
                        if rit.get("alcance"):
                            meta.append(f"**Alcance:** {rit['alcance']}")
                        if rit.get("alvo"):
                            meta.append(f"**Alvo:** {rit['alvo']}")
                        if rit.get("duracao"):
                            meta.append(f"**Duração:** {rit['duracao']}")
                        if rit.get("resistencia"):
                            meta.append(f"**Resistência/Custo:** {rit['resistencia']}")
                        if meta:
                            st.caption(" | ".join(meta))
                        if rit.get("desc"):
                            st.write(rit["desc"])
                    with cr_del:
                        if st.button("Remover", key=f"del_rit_{ficha_id}_{idx_r}", type="secondary", use_container_width=True):
                            filtrados = [item for i, item in enumerate(rituais_salvos) if i != idx_r]
                            api_patch(ficha_url, {"rituais": filtrados})
                            st.rerun()