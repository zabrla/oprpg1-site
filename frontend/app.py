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

    with st.sidebar:
        st.markdown(
            f"""
            <div class="bs-neon-card mb-3 text-center">
                <span class="bs-pill-badge mb-2">CONTA ATIVA</span>
                <h5 class="text-white fw-bold mb-1">{nome_exib}</h5>
                <p class="text-secondary small mb-0">@{usuario.get("username", "")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "🏠 Meus Agentes",
            type="primary" if st.session_state.modo_tela == "agentes" else "secondary",
            use_container_width=True,
        ):
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "agentes"
            st.rerun()

        if st.button(
            "➕ Criar Novo Agente",
            type="primary" if st.session_state.modo_tela == "criar" else "secondary",
            use_container_width=True,
        ):
            st.session_state.ficha_ativa_id = None
            st.session_state.etapa_criacao = 1
            st.session_state.rascunho_ficha = {}
            st.session_state.modo_tela = "criar"
            st.rerun()

        st.markdown("---")
        if st.button("🚪 Sair da Conta", type="secondary", use_container_width=True):
            st.session_state.auth_token = None
            st.session_state.usuario_atual = None
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "agentes"
            st.rerun()

    if st.session_state.modo_tela in ("criar", "ficha"):
        col_voltar, _ = st.columns([1.4, 5])
        with col_voltar:
            if st.button("← Voltar para Agentes", key="top_voltar_agentes", type="secondary", use_container_width=True):
                st.session_state.ficha_ativa_id = None
                st.session_state.modo_tela = "agentes"
                st.rerun()

    if st.session_state.modo_tela == "ficha" and st.session_state.ficha_ativa_id:
        renderizar_ficha(st.session_state.ficha_ativa_id)
    elif st.session_state.modo_tela == "criar":
        renderizar_criacao()
    else:
        renderizar_hub_agentes()