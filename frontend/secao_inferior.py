import os
import sys
import streamlit as st

DIRETORIO_ATUAL = os.path.dirname(os.path.abspath(__file__))
if DIRETORIO_ATUAL not in sys.path:
    sys.path.insert(0, DIRETORIO_ATUAL)

from abas.habilidades import renderizar_aba_habilidades
from abas.rituais import renderizar_aba_rituais
from abas.inventario import renderizar_aba_inventario, formatar_lista_mods
from abas.sobre import renderizar_aba_sobre
from abas.notas import renderizar_aba_notas

def renderizar_secao_inferior(ficha):
    ficha_id = ficha["id"]

    abas = ["Habilidades", "Rituais", "Inventário", "Sobre", "Notas"]
    cols_btn = st.columns(5)

    for idx, nome_aba in enumerate(abas):
        ativa = st.session_state.aba_inferior == nome_aba
        if cols_btn[idx].button(
            nome_aba,
            key=f"nav_inf_{ficha_id}_{nome_aba}",
            type="primary" if ativa else "secondary",
            use_container_width=True
        ):
            st.session_state.aba_inferior = nome_aba
            st.rerun()

    st.write("")

    with st.container(border=True):
        aba_atual = st.session_state.aba_inferior

        if aba_atual == "Habilidades":
            renderizar_aba_habilidades(ficha)
        elif aba_atual == "Rituais":
            renderizar_aba_rituais(ficha)
        elif aba_atual == "Inventário":
            renderizar_aba_inventario(ficha)
        elif aba_atual == "Sobre":
            renderizar_aba_sobre(ficha)
        elif aba_atual == "Notas":
            renderizar_aba_notas(ficha)