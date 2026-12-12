import streamlit as st
from dados import API_BASE
from api_client import api_patch

def salvar_nota(ficha_id, notas_atuais, idx_nota):
    ficha_url = f"{API_BASE}{ficha_id}/"
    novas_notas = []
    for i, nota in enumerate(notas_atuais):
        copia = dict(nota)
        if i == idx_nota:
            copia["titulo"] = st.session_state[f"nota_tit_{ficha_id}_{idx_nota}"]
            copia["conteudo"] = st.session_state[f"nota_txt_{ficha_id}_{idx_nota}"]
        novas_notas.append(copia)
    api_patch(ficha_url, {"notas": novas_notas})

def renderizar_aba_notas(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"

    col_n_tit, col_n_btn = st.columns([3, 1])
    with col_n_tit:
        st.subheader("Anotações")
    with col_n_btn:
        if st.button("+ Criar Nota", type="primary", use_container_width=True, key=f"add_nota_{ficha_id}"):
            notas_atuais = ficha.get("notas", [])
            nova_nota = {"titulo": f"Nota {len(notas_atuais) + 1}", "conteudo": ""}
            api_patch(ficha_url, {"notas": notas_atuais + [nova_nota]})
            st.rerun()

    st.divider()

    notas_salvas = ficha.get("notas", [])
    if not notas_salvas:
        st.caption("Nenhuma anotação criada. Clique em '+ Criar Nota' acima.")
    else:
        cols_notas = st.columns(3)
        for idx_nota, nota in enumerate(notas_salvas):
            titulo_nota = nota.get("titulo", "").strip() or f"Nota {idx_nota + 1}"
            conteudo_nota = nota.get("conteudo", "").strip()
            previa = (conteudo_nota[:45] + "...") if len(conteudo_nota) > 45 else conteudo_nota
            label_expander = f"**{titulo_nota}**" + (f" — {previa}" if previa else " — (Vazia)")

            with cols_notas[idx_nota % 3]:
                with st.expander(label_expander, expanded=False):
                    if conteudo_nota:
                        st.markdown(conteudo_nota)
                        st.divider()
                    else:
                        st.caption("Esta nota ainda está vazia.")

                    cn_tit, cn_del = st.columns([5, 1])
                    with cn_tit:
                        st.text_input(
                            "Título da Nota",
                            value=nota.get("titulo", ""),
                            key=f"nota_tit_{ficha_id}_{idx_nota}",
                            on_change=salvar_nota,
                            args=(ficha_id, notas_salvas, idx_nota)
                        )
                    with cn_del:
                        st.write("")
                        st.write("")
                        if st.button("🗑️", key=f"del_nota_{ficha_id}_{idx_nota}", help="Apagar nota", use_container_width=True):
                            filtradas = [n for i, n in enumerate(notas_salvas) if i != idx_nota]
                            api_patch(ficha_url, {"notas": filtradas})
                            st.rerun()

                    st.text_area(
                        "Texto da Nota",
                        value=nota.get("conteudo", ""),
                        height=160,
                        placeholder="Escreva suas anotações aqui...",
                        key=f"nota_txt_{ficha_id}_{idx_nota}",
                        on_change=salvar_nota,
                        args=(ficha_id, notas_salvas, idx_nota)
                    )