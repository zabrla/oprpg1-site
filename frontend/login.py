import streamlit as st
from api_client import API_LOGIN, API_REGISTRAR, api_post
from tema import renderizar_navbar_bootstrap

def renderizar_tela_login():
    renderizar_navbar_bootstrap()

    st.markdown(
        """
        <div class="text-center my-4">
            <span class="bs-pill-badge mb-3">Sistema de Gestão Paranormal</span>
            <h1 class="display-5 fw-bold text-white mt-2">
                Gerencie Seus Agentes<br>
                <span class="texto-neon">Ordo Realitas Digital</span>
            </h1>
            <p class="text-secondary mx-auto" style="max-width: 540px; font-size: 0.95rem;">
                Crie fichas completas, controle Pontos de Esforço, Sanidade, Rituais e Inventário em tempo real na nuvem.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, col_centro, _ = st.columns([1, 1.35, 1])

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
                                    st.session_state.modo_tela = "agentes"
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
                                    st.session_state.modo_tela = "agentes"
                                    st.rerun()
                                else:
                                    st.error(res.json().get("erro", "Erro ao criar conta."))
                            except Exception as e:
                                st.error(f"Erro ao conectar com o banco de dados: {e}")

    st.markdown(
        """
        <div class="container mt-5 mb-4">
            <h4 class="fw-bold text-white mb-3">Recursos da <span class="texto-neon">Plataforma</span></h4>
            <div class="row g-3">
                <div class="col-md-4">
                    <div class="bs-neon-card">
                        <div class="bs-stat-number mb-2">01</div>
                        <h6 class="text-white fw-bold">Cálculo Automático</h6>
                        <p class="text-secondary small mb-0">Defesa, Bloqueio, Esquiva, DT de Rituais, Limite de PE e Carga calculados instantaneamente.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="bs-neon-card">
                        <div class="bs-stat-number mb-2">02</div>
                        <h6 class="text-white fw-bold">Grimório &amp; Arsenal</h6>
                        <p class="text-secondary small mb-0">Organize rituais de Sangue, Morte, Conhecimento, Energia e Medo junto com seu inventário.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="bs-neon-card">
                        <div class="bs-stat-number mb-2">03</div>
                        <h6 class="text-white fw-bold">Sincronizado na Nuvem</h6>
                        <p class="text-secondary small mb-0">Acesse suas fichas de qualquer dispositivo com salvamento direto no banco de dados.</p>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )