import streamlit as st
from tema import aplicar_tema_bootstrap, renderizar_navbar_bootstrap
from login import renderizar_tela_login
from agentes import renderizar_hub_agentes
from criacao import renderizar_criacao
from ficha import renderizar_ficha

st.set_page_config(
    page_title="Ordo Realitas - Arquivo de Agentes",
    layout="wide",
    initial_sidebar_state="collapsed",
)

aplicar_tema_bootstrap()

defaults_sessao = {
    "auth_token": None,
    "usuario_atual": None,
    "ficha_ativa_id": None,
    "modo_tela": "agentes",
    "etapa_criacao": 1,
    "rascunho_ficha": {},
    "novo_nome": "",
    "novo_icone": "",
    "nova_origem": "Acadêmico",
    "nova_classe": "Combatente",
    "nova_trilha": "",
    "novo_nex": 5,
    "novo_agi": 1,
    "novo_for": 1,
    "novo_int": 1,
    "novo_pre": 1,
    "novo_vig": 1,
    "pericias_origem_escolhidas": [],
    "habilidades_classe_escolhidas": [],
}

for chave, valor_padrao in defaults_sessao.items():
    if chave not in st.session_state:
        st.session_state[chave] = valor_padrao

if not st.session_state.auth_token or not st.session_state.usuario_atual:
    renderizar_tela_login()
else:
    usuario = st.session_state.usuario_atual
    nome_exib = usuario.get("nome_exibicao") or usuario.get("username", "Agente")

    renderizar_navbar_bootstrap(nome_exib)

    if st.session_state.modo_tela == "ficha" and st.session_state.ficha_ativa_id:
        renderizar_ficha(st.session_state.ficha_ativa_id)
    elif st.session_state.modo_tela == "criar":
        renderizar_criacao()
    else:
        renderizar_hub_agentes()