import streamlit as st
from api_client import API_BASE, api_get, api_delete

def renderizar_hub_agentes():
    st.markdown(
        """
        <div class="d-flex flex-wrap justify-content-between align-items-end mb-4">
            <div>
                <span class="bs-pill-badge mb-2">ARQUIVO CENTRAL</span>
                <h1 class="display-6 fw-bold text-white mb-1">
                    Seus <span class="texto-neon">Agentes</span>
                </h1>
                <p class="text-secondary mb-0">
                    Selecione um agente existente para abrir a ficha ou recrute um novo membro para a Ordem.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        res_lista = api_get(API_BASE)
        fichas = res_lista.json() if res_lista.status_code == 200 else []
    except Exception as e:
        st.error(f"Erro ao carregar agentes: {e}")
        fichas = []

    total_agentes = len(fichas)
    maior_nex = max((f.get("nex", 0) for f in fichas), default=0)

    st.markdown(
        f"""
        <div class="row g-3 mb-4">
            <div class="col-6 col-md-3">
                <div class="bs-neon-card text-center py-3">
                    <div class="bs-stat-number">{total_agentes}</div>
                    <div class="text-secondary small fw-semibold mt-1">Agentes Ativos</div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="bs-neon-card text-center py-3">
                    <div class="bs-stat-number">{maior_nex}%</div>
                    <div class="text-secondary small fw-semibold mt-1">Maior NEX</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    itens_grade = [{"tipo": "novo"}] + [{"tipo": "agente", "dados": f} for f in fichas]

    for i in range(0, len(itens_grade), 3):
        cols = st.columns(3, gap="medium")
        for col, item in zip(cols, itens_grade[i:i + 3]):
            with col:
                if item["tipo"] == "novo":
                    with st.container(border=True):
                        st.markdown(
                            """
                            <div class="text-center py-3">
                                <div style="font-size: 2.6rem; line-height: 1; margin-bottom: 0.75rem;">✨</div>
                                <span class="bs-pill-badge mb-2">RECRUTAMENTO</span>
                                <h4 class="text-white fw-bold mt-2 mb-2">Criar Novo Agente</h4>
                                <p class="text-secondary small mb-3">
                                    Defina origem, classe, atributos iniciais e registre uma nova ficha na Ordo Realitas.
                                </p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        if st.button("➕ Criar Agente", key="hub_btn_criar_novo", type="primary", use_container_width=True):
                            st.session_state.ficha_ativa_id = None
                            st.session_state.etapa_criacao = 1
                            st.session_state.rascunho_ficha = {}
                            st.session_state.modo_tela = "criar"
                            st.rerun()
                else:
                    f = item["dados"]
                    ficha_id = f["id"]
                    nome = f.get("nome", "Agente Sem Nome")
                    classe = f.get("classe", "Combatente")
                    origem = f.get("origem", "Desconhecida")
                    nex = f.get("nex", 5)
                    pv_atual = f.get("pv_atual", 0)
                    pv_max = f.get("pv_max", 0)
                    pe_atual = f.get("pe_atual", 0)
                    pe_max = f.get("pe_max", 0)
                    san_atual = f.get("san_atual", 0)
                    san_max = f.get("san_max", 0)
                    icone_b64 = f.get("icone_base64", "")

                    avatar_html = (
                        f'<img src="{icone_b64}" style="width:64px; height:64px; object-fit:cover; border-radius:50%; border:2px solid #a855f7; box-shadow: 0 0 14px rgba(168,85,247,0.45);" />'
                        if icone_b64
                        else '<div style="width:64px; height:64px; border-radius:50%; background:linear-gradient(135deg,#9333ea,#4c1d95); display:flex; align-items:center; justify-content:center; font-size:1.6rem; border:2px solid #c084fc; margin:0 auto;">🕵️</div>'
                    )

                    with st.container(border=True):
                        st.markdown(
                            f"""
                            <div class="d-flex align-items-center gap-3 mb-3">
                                <div>{avatar_html}</div>
                                <div style="min-width: 0;">
                                    <span class="badge rounded-pill mb-1" style="background: rgba(147,51,234,0.28); border:1px solid #a855f7; color:#f3e8ff;">
                                        {classe} • NEX {nex}%
                                    </span>
                                    <h5 class="text-white fw-bold mb-0 text-truncate">{nome}</h5>
                                    <div class="text-secondary small text-truncate">Origem: {origem}</div>
                                </div>
                            </div>
                            <div class="d-flex justify-content-between text-center rounded-4 p-2 mb-3" style="background: rgba(11, 8, 18, 0.75); border: 1px solid rgba(168,85,247,0.18);">
                                <div class="flex-fill">
                                    <div class="text-secondary" style="font-size:0.7rem;">PV</div>
                                    <div class="fw-bold text-white small">{pv_atual}/{pv_max}</div>
                                </div>
                                <div class="flex-fill border-start border-end" style="border-color: rgba(168,85,247,0.2) !important;">
                                    <div class="text-secondary" style="font-size:0.7rem;">PE</div>
                                    <div class="fw-bold text-white small">{pe_atual}/{pe_max}</div>
                                </div>
                                <div class="flex-fill">
                                    <div class="text-secondary" style="font-size:0.7rem;">SAN</div>
                                    <div class="fw-bold text-white small">{san_atual}/{san_max}</div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        col_abrir, col_excluir = st.columns([3, 1])
                        with col_abrir:
                            if st.button("📂 Abrir Ficha", key=f"hub_abrir_{ficha_id}", type="primary", use_container_width=True):
                                st.session_state.ficha_ativa_id = ficha_id
                                st.session_state.modo_tela = "ficha"
                                st.rerun()
                        with col_excluir:
                            if st.button("🗑️", key=f"hub_del_{ficha_id}", help="Excluir agente", type="secondary", use_container_width=True):
                                st.session_state[f"confirmar_del_{ficha_id}"] = True

                        if st.session_state.get(f"confirmar_del_{ficha_id}"):
                            st.warning(f"Excluir **{nome}** permanentemente?")
                            c_sim, c_nao = st.columns(2)
                            with c_sim:
                                if st.button("Sim, excluir", key=f"hub_conf_sim_{ficha_id}", type="primary", use_container_width=True):
                                    api_delete(f"{API_BASE}{ficha_id}/")
                                    st.session_state.pop(f"confirmar_del_{ficha_id}", None)
                                    st.rerun()
                            with c_nao:
                                if st.button("Cancelar", key=f"hub_conf_nao_{ficha_id}", type="secondary", use_container_width=True):
                                    st.session_state.pop(f"confirmar_del_{ficha_id}", None)
                                    st.rerun()