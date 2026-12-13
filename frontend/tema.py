import streamlit as st

def aplicar_tema_bootstrap():
    st.markdown(
        """
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg-base: #0b0812;
                --bg-card: #151022;
                --bg-card-hover: #1c152e;
                --neon-purple: #9333ea;
                --neon-violet: #a855f7;
                --neon-pink: #c084fc;
                --border-glow: rgba(168, 85, 247, 0.28);
                --text-main: #f8fafc;
                --text-muted: #94a3b8;
            }

            .stApp {
                background-color: var(--bg-base);
                background-image:
                    radial-gradient(circle at 50% 0%, rgba(147, 51, 234, 0.35) 0%, rgba(11, 8, 18, 0) 48%),
                    radial-gradient(circle at 0% 55%, rgba(126, 34, 206, 0.22) 0%, rgba(11, 8, 18, 0) 42%),
                    radial-gradient(circle at 100% 80%, rgba(168, 85, 247, 0.18) 0%, rgba(11, 8, 18, 0) 45%);
                color: var(--text-main);
                font-family: 'Plus Jakarta Sans', sans-serif !important;
            }

            header[data-testid="stHeader"] {
                background: transparent !important;
            }

            section[data-testid="stSidebar"],
            div[data-testid="stSidebarCollapsedControl"] {
                display: none !important;
            }

            h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                font-weight: 800 !important;
                color: #ffffff !important;
                letter-spacing: -0.02em;
            }

            .texto-neon {
                background: linear-gradient(90deg, #c084fc 0%, #9333ea 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-weight: 800;
            }

            div[data-testid="stVerticalBlockBorderWrapper"],
            div[data-testid="stForm"] {
                background: linear-gradient(180deg, rgba(26, 19, 43, 0.92) 0%, rgba(17, 12, 29, 0.96) 100%) !important;
                border: 1px solid var(--border-glow) !important;
                border-radius: 22px !important;
                box-shadow: 0 12px 35px rgba(0, 0, 0, 0.55), 0 0 24px rgba(147, 51, 234, 0.12) !important;
                padding: 1.25rem !important;
            }

            .stTextInput input, .stNumberInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
                background-color: #0e0a18 !important;
                color: #f8fafc !important;
                border: 1px solid rgba(168, 85, 247, 0.3) !important;
                border-radius: 14px !important;
            }

            .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
                border-color: #a855f7 !important;
                box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.25) !important;
            }

            div[data-testid="stCheckbox"] label {
                background: rgba(14, 10, 24, 0.85);
                border: 1px solid rgba(168, 85, 247, 0.24);
                border-radius: 999px;
                padding: 0.32rem 0.85rem;
                transition: all 0.18s ease;
                width: 100%;
            }

            div[data-testid="stCheckbox"] label:hover {
                border-color: #a855f7;
                background: rgba(147, 51, 234, 0.16);
            }

            button[kind="primary"], div[data-testid="stFormSubmitButton"] button {
                background: linear-gradient(90deg, #9333ea 0%, #7e22ce 100%) !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 999px !important;
                font-weight: 700 !important;
                padding: 0.55rem 1.4rem !important;
                box-shadow: 0 4px 20px rgba(147, 51, 234, 0.45) !important;
                transition: all 0.2s ease !important;
            }

            button[kind="primary"]:hover, div[data-testid="stFormSubmitButton"] button:hover {
                transform: translateY(-1px);
                box-shadow: 0 6px 26px rgba(168, 85, 247, 0.65) !important;
            }

            button[kind="secondary"] {
                background-color: rgba(25, 18, 41, 0.85) !important;
                color: #e2e8f0 !important;
                border: 1px solid rgba(168, 85, 247, 0.4) !important;
                border-radius: 999px !important;
                font-weight: 600 !important;
            }

            button[kind="secondary"]:hover {
                border-color: #c084fc !important;
                background-color: rgba(147, 51, 234, 0.2) !important;
            }

            button[data-baseweb="tab"] {
                background-color: rgba(21, 16, 34, 0.8) !important;
                border: 1px solid rgba(168, 85, 247, 0.22) !important;
                border-radius: 999px !important;
                padding: 0.4rem 1.1rem !important;
                margin-right: 0.45rem !important;
                color: #cbd5e1 !important;
                font-weight: 600 !important;
            }

            button[data-baseweb="tab"][aria-selected="true"] {
                background: linear-gradient(90deg, #9333ea 0%, #7e22ce 100%) !important;
                color: #ffffff !important;
                border-color: transparent !important;
                box-shadow: 0 0 16px rgba(147, 51, 234, 0.5) !important;
            }

            div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"] {
                display: none !important;
            }

            div[data-testid="stMetricValue"] {
                color: #a855f7 !important;
                font-weight: 800 !important;
            }

            .bs-navbar-custom {
                background: rgba(19, 14, 32, 0.78);
                backdrop-filter: blur(14px);
                border: 1px solid var(--border-glow);
                border-radius: 999px;
                padding: 0.65rem 1.4rem;
                margin-bottom: 1.5rem;
            }

            .bs-pill-badge {
                background: linear-gradient(90deg, #9333ea, #6d28d9);
                color: #fff;
                font-size: 0.72rem;
                font-weight: 700;
                padding: 0.3rem 0.95rem;
                border-radius: 999px;
                display: inline-block;
                box-shadow: 0 0 16px rgba(147, 51, 234, 0.45);
                letter-spacing: 0.03em;
            }

            .bs-neon-card {
                background: linear-gradient(180deg, #1b132e 0%, #110c1e 100%);
                border: 1px solid rgba(168, 85, 247, 0.26);
                border-radius: 22px;
                padding: 1.25rem;
                transition: transform 0.2s ease, border-color 0.2s ease;
                height: 100%;
            }

            .bs-neon-card:hover {
                transform: translateY(-4px);
                border-color: #a855f7;
                box-shadow: 0 10px 30px rgba(147, 51, 234, 0.25);
            }

            .bs-stat-number {
                font-size: 2.1rem;
                font-weight: 800;
                color: #a855f7;
                line-height: 1.1;
            }

            .st-key-header_ordo_realitas {
                background: rgba(19, 14, 32, 0.85) !important;
                backdrop-filter: blur(14px) !important;
                border: 1px solid rgba(168, 85, 247, 0.32) !important;
                border-radius: 999px !important;
                padding: 0.55rem 1.4rem !important;
                margin-bottom: 1.5rem !important;
                box-shadow: 0 8px 28px rgba(0, 0, 0, 0.45), 0 0 18px rgba(147, 51, 234, 0.14) !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def renderizar_navbar_bootstrap(usuario_nome=None):
    if not usuario_nome:
        st.markdown(
            """
            <div class="bs-navbar-custom d-flex flex-wrap justify-content-between align-items-center">
                <div class="d-flex align-items-center gap-3">
                    <span class="fw-bold fs-5 text-white">ORDO<span style="color:#a855f7;">REALITAS</span></span>
                    <span class="d-none d-md-inline text-secondary small">Arquivo Confidencial &amp; Fichas</span>
                </div>
                <div class="d-flex align-items-center gap-2">
                    <span class="bs-pill-badge">Acesso Restrito • Ordo Realitas</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    with st.container(key="header_ordo_realitas"):
        col_brand, col_agentes, col_user, col_sair = st.columns([4.2, 1.5, 1.8, 1.0], vertical_alignment="center")
        with col_brand:
            st.markdown(
                """
                <div class="d-flex align-items-center gap-3" style="padding: 0.2rem 0;">
                    <span class="fw-bold fs-5 text-white">ORDO<span style="color:#a855f7;">REALITAS</span></span>
                    <span class="d-none d-lg-inline text-secondary small">Arquivo Confidencial &amp; Fichas</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_agentes:
            if st.button(
                "Meus Agentes",
                key="header_btn_meus_agentes",
                type="primary" if st.session_state.get("modo_tela") == "agentes" else "secondary",
                use_container_width=True,
            ):
                st.session_state.ficha_ativa_id = None
                st.session_state.modo_tela = "agentes"
                st.rerun()
        with col_user:
            st.markdown(
                f"""
                <div class="text-center">
                    <span class="badge rounded-pill px-3 py-2" style="background: rgba(147, 51, 234, 0.25); border: 1px solid #a855f7; color: #f3e8ff;">
                        Agente: {usuario_nome}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_sair:
            if st.button("Sair", key="header_btn_sair", type="secondary", use_container_width=True):
                st.session_state.auth_token = None
                st.session_state.usuario_atual = None
                st.session_state.ficha_ativa_id = None
                st.session_state.modo_tela = "agentes"
                st.rerun()