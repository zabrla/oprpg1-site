import streamlit as st
from tema import aplicar_tema_bootstrap, renderizar_navbar_bootstrap
from login import renderizar_tela_login
from api_client import API_BASE, api_get
from criacao import renderizar_criacao
from ficha import renderizar_ficha

st.set_page_config(
    page_title="Ordo Realitas - Arquivo de Agentes",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded",
)

aplicar_tema_bootstrap()

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "ficha_ativa_id" not in st.session_state:
    st.session_state.ficha_ativa_id = None
if "modo_tela" not in st.session_state:
    st.session_state.modo_tela = "criar"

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

        if st.button("➕ Novo Agente", type="primary", use_container_width=True):
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "criar"
            st.rerun()

        st.markdown("---")
        st.markdown("#### 📁 Seus Agentes")

        try:
            res_lista = api_get(API_BASE)
            fichas = res_lista.json() if res_lista.status_code == 200 else []
        except Exception as e:
            st.error(f"Erro ao carregar fichas: {e}")
            fichas = []

        if not fichas:
            st.caption("Nenhum agente cadastrado ainda.")
        else:
            for f in fichas:
                label_btn = f"{f.get('nome', 'Sem Nome')} • {f.get('classe', '')} (NEX {f.get('nex', 5)}%)"
                tipo_btn = "primary" if st.session_state.ficha_ativa_id == f["id"] and st.session_state.modo_tela == "ficha" else "secondary"
                if st.button(label_btn, key=f"nav_ficha_{f['id']}", type=tipo_btn, use_container_width=True):
                    st.session_state.ficha_ativa_id = f["id"]
                    st.session_state.modo_tela = "ficha"
                    st.rerun()

        st.markdown("---")
        if st.button("🚪 Sair da Conta", type="secondary", use_container_width=True):
            st.session_state.auth_token = None
            st.session_state.usuario_atual = None
            st.session_state.ficha_ativa_id = None
            st.session_state.modo_tela = "criar"
            st.rerun()

    if st.session_state.modo_tela == "ficha" and st.session_state.ficha_ativa_id:
        renderizar_ficha(st.session_state.ficha_ativa_id)
    else:
        renderizar_criacao()