import streamlit as st
from dados import API_BASE
from api_client import api_patch

def salvar_sobre(ficha_id):
    ficha_url = f"{API_BASE}{ficha_id}/"
    sobre_payload = {
        "aparencia": st.session_state[f"sobre_apar_{ficha_id}"],
        "personalidade": st.session_state[f"sobre_pers_{ficha_id}"],
        "lore": st.session_state[f"sobre_lore_{ficha_id}"],
        "objetivo": st.session_state[f"sobre_obj_{ficha_id}"],
    }
    api_patch(ficha_url, {"sobre": sobre_payload})

def renderizar_aba_sobre(ficha):
    ficha_id = ficha["id"]
    sobre_dados = ficha.get("sobre", {})

    col_esq, col_dir = st.columns(2, gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown(
                """
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Perfil &amp; Traços</h4>
                    <span class="bs-pill-badge">IDENTIDADE</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.text_area(
                "Aparência",
                value=sobre_dados.get("aparencia", ""),
                height=160,
                placeholder="Traços físicos, vestimentas, cicatrizes, idade...",
                key=f"sobre_apar_{ficha_id}",
                on_change=salvar_sobre,
                args=(ficha_id,),
            )
            st.text_area(
                "Personalidade",
                value=sobre_dados.get("personalidade", ""),
                height=160,
                placeholder="Comportamento, medos, manias, postura em equipe...",
                key=f"sobre_pers_{ficha_id}",
                on_change=salvar_sobre,
                args=(ficha_id,),
            )

    with col_dir:
        with st.container(border=True):
            st.markdown(
                """
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h4 class="text-white fw-bold mb-0">Histórico &amp; Motivação</h4>
                    <span class="bs-pill-badge">DOSSIÊ</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.text_area(
                "Histórico (Lore)",
                value=sobre_dados.get("lore", ""),
                height=160,
                placeholder="Passado, primeiro contato com o paranormal, entrada na Ordem...",
                key=f"sobre_lore_{ficha_id}",
                on_change=salvar_sobre,
                args=(ficha_id,),
            )
            st.text_area(
                "Objetivo",
                value=sobre_dados.get("objetivo", ""),
                height=160,
                placeholder="O que motiva o agente a continuar enfrentando o Outro Lado...",
                key=f"sobre_obj_{ficha_id}",
                on_change=salvar_sobre,
                args=(ficha_id,),
            )