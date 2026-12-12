import streamlit as st
from api_client import API_BASE, api_get
from login import renderizar_tela_login
from criacao import renderizar_criacao
from ficha import renderizar_ficha

st.set_page_config(page_title="Ordem Paranormal RPG - Fichas", layout="wide")

if "auth_token" not in st.session_state:
    st.session_state.auth_token = ""
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "etapa_criacao" not in st.session_state:
    st.session_state.etapa_criacao = 1
if "novo_nome" not in st.session_state:
    st.session_state.novo_nome = ""
if "nova_classe" not in st.session_state:
    st.session_state.nova_classe = "Combatente"
if "novo_icone_b64" not in st.session_state:
    st.session_state.novo_icone_b64 = ""
if "nova_origem" not in st.session_state:
    st.session_state.nova_origem = "Acadêmico"
if "novos_atributos" not in st.session_state:
    st.session_state.novos_atributos = {
        "agilidade": 1,
        "forca": 1,
        "intelecto": 1,
        "presenca": 1,
        "vigor": 1,
    }
if "modo_tela" not in st.session_state:
    st.session_state.modo_tela = "criar"
if "ficha_ativa_id" not in st.session_state:
    st.session_state.ficha_ativa_id = None
if "confirmar_exclusao" not in st.session_state:
    st.session_state.confirmar_exclusao = False
if "ultimo_roll_header" not in st.session_state:
    st.session_state.ultimo_roll_header = None
if "ultimo_roll_pericia" not in st.session_state:
    st.session_state.ultimo_roll_pericia = None
if "ultimo_roll_combate" not in st.session_state:
    st.session_state.ultimo_roll_combate = None
if "aba_inferior" not in st.session_state:
    st.session_state.aba_inferior = "Habilidades"

if not st.session_state.auth_token or not st.session_state.usuario_atual:
    renderizar_tela_login()
    st.stop()

res = api_get(API_BASE)
if res.status_code == 401:
    st.session_state.auth_token = ""
    st.session_state.usuario_atual = None
    st.rerun()
elif res.status_code != 200:
    st.error("Erro ao conectar com o servidor Django.")
    st.stop()

fichas = res.json()
user_info = st.session_state.usuario_atual

st.sidebar.title("Ordo Realitas")
st.sidebar.markdown(f"Agente: **{user_info.get('nome_exibicao')}** (`@{user_info.get('username')}`)")

if st.sidebar.button("Sair da Conta", use_container_width=True):
    st.session_state.auth_token = ""
    st.session_state.usuario_atual = None
    st.session_state.ficha_ativa_id = None
    st.rerun()

st.sidebar.divider()

if st.sidebar.button("+ Criar Nova Ficha", use_container_width=True):
    st.session_state.modo_tela = "criar"
    st.session_state.etapa_criacao = 1
    st.session_state.confirmar_exclusao = False
    st.rerun()

if fichas:
    st.sidebar.divider()
    st.sidebar.subheader("Meus Agentes")
    for f in fichas:
        if st.sidebar.button(f"{f['nome']} ({f['classe']})", key=f"side_{f['id']}", use_container_width=True):
            st.session_state.ficha_ativa_id = f["id"]
            st.session_state.modo_tela = "ficha"
            st.session_state.confirmar_exclusao = False
            st.session_state.ultimo_roll_header = None
            st.session_state.ultimo_roll_pericia = None
            st.session_state.ultimo_roll_combate = None
            st.rerun()

if st.session_state.modo_tela == "criar":
    renderizar_criacao()
elif st.session_state.modo_tela == "ficha":
    if not fichas:
        st.session_state.modo_tela = "criar"
        st.rerun()
    ficha_atual = next((f for f in fichas if f["id"] == st.session_state.ficha_ativa_id), fichas[0])
    renderizar_ficha(ficha_atual)