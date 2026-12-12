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
    st.subheader("Sobre o Personagem")
    sobre_dados = ficha.get("sobre", {})

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.text_area(
            "Aparência",
            value=sobre_dados.get("aparencia", ""),
            height=130,
            placeholder="Traços físicos, vestimentas, cicatrizes, idade...",
            key=f"sobre_apar_{ficha_id}",
            on_change=salvar_sobre,
            args=(ficha_id,)
        )
        st.text_area(
            "Personalidade",
            value=sobre_dados.get("personalidade", ""),
            height=130,
            placeholder="Comportamento, medos, manias, postura em equipe...",
            key=f"sobre_pers_{ficha_id}",
            on_change=salvar_sobre,
            args=(ficha_id,)
        )
    with col_s2:
        st.text_area(
            "Histórico (Lore)",
            value=sobre_dados.get("lore", ""),
            height=130,
            placeholder="Passado, primeiro contato com o paranormal, entrada na Ordem...",
            key=f"sobre_lore_{ficha_id}",
            on_change=salvar_sobre,
            args=(ficha_id,)
        )
        st.text_area(
            "Objetivo",
            value=sobre_dados.get("objetivo", ""),
            height=130,
            placeholder="O que motiva o agente a continuar enfrentando o Outro Lado...",
            key=f"sobre_obj_{ficha_id}",
            on_change=salvar_sobre,
            args=(ficha_id,)
        )