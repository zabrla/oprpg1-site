import streamlit as st
from api_client import API_LOGIN, API_REGISTRAR, api_post

def renderizar_tela_login():
    st.markdown("<h1 style='text-align: center;'>Ordo Realitas - Arquivo de Agentes</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Acesse sua conta para gerenciar seus personagens, rituais e equipamentos.</p>", unsafe_allow_html=True)
    st.write("")

    _, col_centro, _ = st.columns([1, 1.3, 1])

    with col_centro:
        with st.container(border=True):
            aba_entrar, aba_cadastrar = st.tabs(["Entrar", "Criar Conta"])

            with aba_entrar:
                with st.form("form_login_usuario", border=False):
                    login_user = st.text_input("Usuário", placeholder="Seu nome de usuário")
                    login_senha = st.text_input("Senha", type="password", placeholder="Sua senha")

                    if st.form_submit_button("Entrar na Conta", type="primary", use_container_width=True):
                        if not login_user.strip() or not login_senha:
                            st.error("Preencha usuário e senha.")
                        else:
                            try:
                                res = api_post(API_LOGIN, {
                                    "username": login_user.strip(),
                                    "senha": login_senha
                                })
                                if res.status_code == 200:
                                    dados_user = res.json()
                                    st.session_state.auth_token = dados_user["token"]
                                    st.session_state.usuario_atual = dados_user
                                    st.session_state.ficha_ativa_id = None
                                    st.session_state.modo_tela = "criar"
                                    st.rerun()
                                else:
                                    st.error(res.json().get("erro", "Falha ao realizar login."))
                            except Exception as e:
                                st.error(f"Erro ao conectar com o banco de dados: {e}")

            with aba_cadastrar:
                with st.form("form_registro_usuario", border=False):
                    reg_nome = st.text_input("Nome de Exibição", placeholder="Ex: Arthur Cervero")
                    reg_user = st.text_input("Usuário *", placeholder="Mínimo 3 caracteres (sem espaços)")
                    reg_senha = st.text_input("Senha *", type="password", placeholder="Mínimo 4 caracteres")
                    reg_senha_conf = st.text_input("Confirmar Senha *", type="password")

                    if st.form_submit_button("Cadastrar e Entrar", type="primary", use_container_width=True):
                        if not reg_user.strip() or not reg_senha:
                            st.error("Preencha todos os campos obrigatórios.")
                        elif reg_senha != reg_senha_conf:
                            st.error("As senhas não coincidem.")
                        else:
                            try:
                                res = api_post(API_REGISTRAR, {
                                    "nome_exibicao": reg_nome.strip(),
                                    "username": reg_user.strip(),
                                    "senha": reg_senha
                                })
                                if res.status_code == 201:
                                    dados_user = res.json()
                                    st.session_state.auth_token = dados_user["token"]
                                    st.session_state.usuario_atual = dados_user
                                    st.session_state.ficha_ativa_id = None
                                    st.session_state.modo_tela = "criar"
                                    st.rerun()
                                else:
                                    st.error(res.json().get("erro", "Erro ao criar conta."))
                            except Exception as e:
                                st.error(f"Erro ao conectar com o banco de dados: {e}")