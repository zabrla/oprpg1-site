import streamlit as st
from tema import aplicar_tema_bootstrap, renderizar_navbar_bootstrap
from login import renderizar_tela_login
from agentes import renderizar_hub_agentes
from criacao import renderizar_criacao
from ficha import renderizar_ficha

st.set_page_config(
    page_title="Ordo Realitas - Arquivo de Agentes",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="collapsed",
)

aplicar_tema_bootstrap()

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "ficha_ativa_id" not in st.session_state:
    st.session_state.ficha_ativa_id = None
if "modo_tela" not in st.session_state:
    st.session_state.modo_tela = "agentes"
if "etapa_criacao" not in st.session_state:
    st.session_state.etapa_criacao = 1
if "rascunho_ficha" not in st.session_state:
    st.session_state.rascunho_ficha = {}

if not st.session_state.auth_token or not st.session_state.usuario_atual:
    renderizar_tela_login()
else:
    usuario = st.session_state.usuario_atual
    nome_exib = usuario.get("nome_exibicao") or usuario.get("username", "Agente")

    renderizar_navbar_bootstrap(nome_exib)

    col_agentes, col_criar, col_espaco, col_sair = st.columns([1.3, 1.5, 4.2, 1.2])

    with col_agentes:
        if st.button(
            "🏠 Meus Agentes",
            key="top_nav_agentes",
            type="primary" if st.session_state.modo_tela == "agentes" else "secondary",
            use_container_width=True,
        ):
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "agentes"
            st.rerun()

    with col_criar:
        if st.button(
            "➕ Criar Novo Agente",
            key="top_nav_criar",
            type="primary" if st.session_state.modo_tela == "criar" else "secondary",
            use_container_width=True,
        ):
            st.session_state.ficha_ativa_id = None
            st.session_state.etapa_criacao = 1
            st.session_state.rascunho_ficha = {}
            st.session_state.modo_tela = "criar"
            st.rerun()

    with col_sair:
        if st.button("🚪 Sair", key="top_nav_sair", type="secondary", use_container_width=True):
            st.session_state.auth_token = None
            st.session_state.usuario_atual = None
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "agentes"
            st.rerun()

    st.write("")

    if st.session_state.modo_tela == "ficha" and st.session_state.ficha_ativa_id:
        renderizar_ficha(st.session_state.ficha_ativa_id)
    elif st.session_state.modo_tela == "criar":
        renderizar_criacao()
    else:
        renderizar_hub_agentes()