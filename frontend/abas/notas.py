import streamlit as st
from dados import API_BASE
from api_client import api_patch

def salvar_nota_editada(ficha_id, notas_base, idx_nota):
    ficha_url = f"{API_BASE}{ficha_id}/"
    nova_lista = []
    for i, nota in enumerate(notas_base):
        if i == idx_nota:
            nova_lista.append({
                "titulo": st.session_state[f"nota_tit_{ficha_id}_{idx_nota}"],
                "conteudo": st.session_state[f"nota_txt_{ficha_id}_{idx_nota}"],
            })
        else:
            nova_lista.append(dict(nota))
    api_patch(ficha_url, {"notas": nova_lista})

def renderizar_aba_notas(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"
    notas_salvas = ficha.get("notas", [])

    col_esq, col_dir = st.columns([1.0, 1.4], gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown(
                """
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Nova Anotação</h4>
                    <span class="bs-pill-badge">DIÁRIO DE CAMPO</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.form(key=f"form_nova_nota_{ficha_id}", clear_on_submit=True, border=False):
                novo_tit = st.text_input("Título", placeholder="Ex: Pistas da Mansão, NPCs, Teorias...")
                novo_txt = st.text_area("Anotação", height=180, placeholder="Escreva suas anotações de investigação...")
                if st.form_submit_button("Criar Nota", type="primary", use_container_width=True):
                    tit_final = novo_tit.strip() if novo_tit.strip() else f"Nota #{len(notas_salvas) + 1}"
                    nova_nota = {"titulo": tit_final, "conteudo": novo_txt.strip()}
                    api_patch(ficha_url, {"notas": [nova_nota] + notas_salvas})
                    st.rerun()

    with col_dir:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Anotações Salvas</h4>
                    <span class="bs-pill-badge">{len(notas_salvas)} NOTA(S)</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if not notas_salvas:
                st.markdown(
                    """
                    <div class="rounded-4 p-4 text-center" style="background: rgba(11, 8, 18, 0.72); border: 1px dashed rgba(168,85,247,0.3);">
                        <div class="text-secondary">Nenhuma nota registrada ainda.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                with st.container(height=480, border=False):
                    for idx_n, nota in enumerate(notas_salvas):
                        tit_n = nota.get("titulo") or f"Nota #{idx_n + 1}"
                        cont_n = nota.get("conteudo", "")
                        previa = (cont_n[:55] + "...") if len(cont_n) > 55 else cont_n
                        label_exp = f"{tit_n} — {previa}" if previa else tit_n

                        with st.expander(label_exp, expanded=False):
                            if cont_n:
                                st.markdown(cont_n)
                                st.write("")
                            st.text_input(
                                "Título",
                                value=tit_n,
                                key=f"nota_tit_{ficha_id}_{idx_n}",
                                on_change=salvar_nota_editada,
                                args=(ficha_id, notas_salvas, idx_n),
                            )
                            st.text_area(
                                "Conteúdo",
                                value=cont_n,
                                height=130,
                                key=f"nota_txt_{ficha_id}_{idx_n}",
                                on_change=salvar_nota_editada,
                                args=(ficha_id, notas_salvas, idx_n),
                            )
                            if st.button("Apagar Nota", key=f"del_nota_{ficha_id}_{idx_n}", type="secondary", use_container_width=True):
                                filtradas = [item for i, item in enumerate(notas_salvas) if i != idx_n]
                                api_patch(ficha_url, {"notas": filtradas})
                                st.rerun()