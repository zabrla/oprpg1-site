import streamlit as st
import base64
from dados import API_BASE, ORIGENS, CLASSES_INFO
from api_client import api_post

def renderizar_criacao():
    etapa_atual = st.session_state.etapa_criacao

    etapas_labels = [
        (1, "Identidade"),
        (2, "Origem"),
        (3, "Classe"),
        (4, "Atributos"),
    ]

    cols_nav = st.columns(4, gap="small")
    for idx, (num, titulo) in enumerate(etapas_labels):
        ativo = etapa_atual == num
        concluido = etapa_atual > num
        if ativo:
            estilo = "background: linear-gradient(90deg, #9333ea 0%, #7e22ce 100%); color: #ffffff; border: 1px solid #c084fc; box-shadow: 0 0 16px rgba(147, 51, 234, 0.45);"
        elif concluido:
            estilo = "background: rgba(147, 51, 234, 0.22); color: #e9d5ff; border: 1px solid rgba(168, 85, 247, 0.45);"
        else:
            estilo = "background: rgba(21, 16, 34, 0.75); color: #94a3b8; border: 1px solid rgba(168, 85, 247, 0.18);"

        cols_nav[idx].markdown(
            f"""
            <div style="{estilo} border-radius: 999px; padding: 0.55rem 1rem; text-align: center; font-weight: 700; font-size: 0.88rem; margin-bottom: 1rem;">
                0{num} • {titulo}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if etapa_atual == 1:
        col_form, col_preview = st.columns([1.45, 1], gap="large")

        with col_form:
            with st.container(border=True):
                st.markdown("#### Identidade do Agente")
                st.caption("Defina o nome de registro e uma foto opcional para o arquivo da Ordem.")

                col_nome, col_vazio = st.columns([1.6, 0.4])
                with col_nome:
                    nome_input = st.text_input(
                        "Nome do Agente *",
                        value=st.session_state.novo_nome,
                        placeholder="Ex: Arthur Cervero",
                    )

                imagem_upload = st.file_uploader(
                    "Foto de Perfil (PNG ou JPG - Opcional)",
                    type=["png", "jpg", "jpeg"],
                )
                if imagem_upload is not None:
                    bytes_img = imagem_upload.getvalue()
                    st.session_state.novo_icone_b64 = base64.b64encode(bytes_img).decode("utf-8")

                st.write("")
                col_btn_prox, col_btn_esp = st.columns([1, 1])
                with col_btn_prox:
                    if st.button("Avançar para Origem", type="primary", use_container_width=True):
                        if not nome_input.strip():
                            st.error("Informe o nome do agente para continuar.")
                        else:
                            st.session_state.novo_nome = nome_input.strip()
                            st.session_state.etapa_criacao = 2
                            st.rerun()

        with col_preview:
            nome_prev = nome_input.strip() if nome_input.strip() else "Novo Agente"
            iniciais = nome_prev[:2].upper()
            if st.session_state.novo_icone_b64:
                avatar_html = f'<img src="data:image/png;base64,{st.session_state.novo_icone_b64}" style="width:96px; height:96px; object-fit:cover; border-radius:50%; border:2px solid #a855f7; box-shadow: 0 0 18px rgba(168,85,247,0.45);" />'
            else:
                avatar_html = f'<div style="width:96px; height:96px; border-radius:50%; background:linear-gradient(135deg,#9333ea,#4c1d95); display:flex; align-items:center; justify-content:center; font-size:1.75rem; font-weight:800; color:#ffffff; border:2px solid #c084fc; margin:0 auto;">{iniciais}</div>'

            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="text-center py-3">
                        <span class="bs-pill-badge mb-3">PRÉVIA DO REGISTRO</span>
                        <div class="my-3">{avatar_html}</div>
                        <h4 class="text-white fw-bold mb-1">{nome_prev}</h4>
                        <p class="text-secondary small mb-0">NEX 5% • Recruta Ordo Realitas</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.session_state.novo_icone_b64:
                    if st.button("Remover Foto", key="btn_remover_foto_et1", type="secondary", use_container_width=True):
                        st.session_state.novo_icone_b64 = ""
                        st.rerun()

    elif etapa_atual == 2:
        col_lista, col_detalhes = st.columns([1.25, 1.35], gap="large")

        with col_lista:
            with st.container(border=True):
                st.markdown("#### Selecione a Origem")
                busca_origem = st.text_input(
                    "Filtrar origem",
                    placeholder="Buscar por nome ou perícia...",
                    label_visibility="collapsed",
                ).strip().lower()

                origens_filtradas = [
                    nome for nome, info in ORIGENS.items()
                    if not busca_origem
                    or busca_origem in nome.lower()
                    or any(busca_origem in p.lower() for p in info["pericias"])
                ]

                if not origens_filtradas:
                    st.info("Nenhuma origem encontrada para esse filtro.")
                else:
                    with st.container(height=360, border=False):
                        for i in range(0, len(origens_filtradas), 2):
                            c1, c2 = st.columns(2, gap="small")
                            for col_o, nome_o in zip([c1, c2], origens_filtradas[i:i + 2]):
                                selecionada = st.session_state.nova_origem == nome_o
                                with col_o:
                                    if st.button(
                                        nome_o,
                                        key=f"btn_orig_{nome_o}",
                                        type="primary" if selecionada else "secondary",
                                        use_container_width=True,
                                    ):
                                        st.session_state.nova_origem = nome_o
                                        st.rerun()

        with col_detalhes:
            origem_sel = st.session_state.nova_origem
            dados_origem = ORIGENS[origem_sel]
            pericias_badges = "".join(
                f'<span class="badge rounded-pill me-2 mb-1 px-3 py-2" style="background: rgba(147,51,234,0.28); border: 1px solid #a855f7; color: #f3e8ff;">{p}</span>'
                for p in dados_origem["pericias"]
            )

            with st.container(border=True):
                st.markdown(
                    f"""
                    <span class="bs-pill-badge mb-2">ORIGEM SELECIONADA</span>
                    <h3 class="text-white fw-bold mt-2 mb-2">{origem_sel}</h3>
                    <p class="text-secondary small mb-3" style="min-height: 3.6rem;">{dados_origem["descricao"]}</p>
                    <div class="mb-3">
                        <div class="text-white fw-bold small mb-2">Perícias Treinadas</div>
                        <div>{pericias_badges}</div>
                    </div>
                    <div class="rounded-4 p-3" style="background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.25); min-height: 6.5rem;">
                        <div class="text-uppercase fw-bold small mb-1" style="color: #c084fc;">
                            Poder: {dados_origem["poder"]}
                        </div>
                        <div class="text-secondary small mb-0">{dados_origem["poder_desc"]}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.write("")
                col_v2, col_av2 = st.columns(2, gap="small")
                with col_v2:
                    if st.button("Voltar", key="btn_voltar_et2", type="secondary", use_container_width=True):
                        st.session_state.etapa_criacao = 1
                        st.rerun()
                with col_av2:
                    if st.button("Avançar para Classe", key="btn_avancar_et2", type="primary", use_container_width=True):
                        st.session_state.etapa_criacao = 3
                        st.rerun()

    elif etapa_atual == 3:
        classes_items = list(CLASSES_INFO.items())

        for row_idx in range(0, len(classes_items), 2):
            cols_cls = st.columns(2, gap="medium")
            for col_c, (nome_classe, info_classe) in zip(cols_cls, classes_items[row_idx:row_idx + 2]):
                selecionada = st.session_state.nova_classe == nome_classe
                badge_status = "SELECIONADA" if selecionada else "CLASSE"
                habilidades_html = "".join(
                    f'<div class="mb-2"><strong class="text-white small">{hab["nome"]}:</strong> <span class="text-secondary small">{hab["desc"]}</span></div>'
                    for hab in info_classe["poderes_5"]
                )

                with col_c:
                    with st.container(border=True):
                        st.markdown(
                            f"""
                            <div style="display: flex; flex-direction: column; height: 390px;">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <h4 class="text-white fw-bold mb-0">{nome_classe}</h4>
                                    <span class="bs-pill-badge">{badge_status}</span>
                                </div>
                                <p class="text-secondary small mb-3" style="height: 3.4rem; overflow: hidden;">{info_classe["descricao"]}</p>
                                <div style="display: flex; justify-content: space-between; text-align: center; border-radius: 14px; padding: 0.55rem 0.4rem; margin-bottom: 0.75rem; background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.22);">
                                    <div style="flex: 1;">
                                        <div class="text-secondary" style="font-size:0.68rem;">PV INICIAL</div>
                                        <div class="fw-bold text-white small">{info_classe["pv_base"]} + VIG</div>
                                    </div>
                                    <div style="flex: 1; border-left: 1px solid rgba(168,85,247,0.2); border-right: 1px solid rgba(168,85,247,0.2);">
                                        <div class="text-secondary" style="font-size:0.68rem;">PE INICIAL</div>
                                        <div class="fw-bold text-white small">{info_classe["pe_base"]} + PRE</div>
                                    </div>
                                    <div style="flex: 1;">
                                        <div class="text-secondary" style="font-size:0.68rem;">SAN INICIAL</div>
                                        <div class="fw-bold text-white small">{info_classe["san_base"]}</div>
                                    </div>
                                </div>
                                <div class="text-secondary small mb-2" style="height: 2.5rem; overflow: hidden;">
                                    <strong class="text-white">Proficiências:</strong> {info_classe["proficiencias"]}
                                </div>
                                <div style="flex: 1; overflow-y: auto; border-radius: 14px; padding: 0.75rem; background: rgba(11, 8, 18, 0.65); border: 1px solid rgba(168,85,247,0.18);">
                                    {habilidades_html}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.write("")
                        if selecionada:
                            st.button(
                                "Classe Selecionada",
                                key=f"sel_cls_{nome_classe}",
                                type="primary",
                                use_container_width=True,
                                disabled=True,
                            )
                        else:
                            if st.button(
                                f"Escolher {nome_classe}",
                                key=f"sel_cls_{nome_classe}",
                                type="secondary",
                                use_container_width=True,
                            ):
                                st.session_state.nova_classe = nome_classe
                                st.rerun()

        st.write("")
        col_v3, col_esp3, col_av3 = st.columns([1.2, 2.6, 1.4])
        with col_v3:
            if st.button("Voltar para Origem", key="btn_voltar_et3", type="secondary", use_container_width=True):
                st.session_state.etapa_criacao = 2
                st.rerun()
        with col_av3:
            if st.button("Avançar para Atributos", key="btn_avancar_et3", type="primary", use_container_width=True):
                st.session_state.etapa_criacao = 4
                st.rerun()

    elif etapa_atual == 4:
        atributos_definicoes = [
            ("agilidade", "AGI", "Agilidade", "Reflexos, furtividade e defesa."),
            ("forca", "FOR", "Força", "Combate corpo a corpo e carga."),
            ("intelecto", "INT", "Intelecto", "Raciocínio, investigação e perícias."),
            ("presenca", "PRE", "Presença", "Vontade, social e Pontos de Esforço."),
            ("vigor", "VIG", "Vigor", "Resistência física e Pontos de Vida."),
        ]

        cols_attr_dist = st.columns(5, gap="small")
        valores_atuais = {}

        for idx, (chave, sigla, titulo_attr, desc_attr) in enumerate(atributos_definicoes):
            with cols_attr_dist[idx]:
                with st.container(border=True):
                    st.markdown(
                        f"""
                        <div class="text-center mb-2">
                            <span class="bs-pill-badge mb-1">{sigla}</span>
                            <div class="text-white fw-bold mt-1">{titulo_attr}</div>
                            <div class="text-secondary" style="font-size: 0.75rem; height: 2.3rem; display: flex; align-items: center; justify-content: center;">{desc_attr}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    val = st.number_input(
                        titulo_attr,
                        min_value=0,
                        max_value=3,
                        value=st.session_state.novos_atributos[chave],
                        step=1,
                        key=f"dist_{chave}",
                        label_visibility="collapsed",
                    )
                    st.session_state.novos_atributos[chave] = val
                    valores_atuais[chave] = val

        lista_vals = list(valores_atuais.values())
        qtd_zeros = lista_vals.count(0)
        pontos_restantes = 9 - sum(lista_vals)

        erros_validacao = []
        if qtd_zeros > 1:
            erros_validacao.append("Apenas um atributo pode ser reduzido para 0.")
        if any(v > 3 for v in lista_vals):
            erros_validacao.append("O valor máximo inicial de cada atributo é 3.")
        if pontos_restantes > 0:
            erros_validacao.append(f"Distribua mais {pontos_restantes} ponto(s) para finalizar.")
        elif pontos_restantes < 0:
            erros_validacao.append(f"Você excedeu o limite em {abs(pontos_restantes)} ponto(s).")

        if erros_validacao:
            status_texto = " • ".join(erros_validacao)
            status_cor = "#f87171"
            status_bg = "rgba(239, 68, 68, 0.14)"
            status_borda = "rgba(248, 113, 113, 0.35)"
        else:
            status_texto = "Distribuição válida. Pronto para finalizar."
            status_cor = "#c084fc"
            status_bg = "rgba(147, 51, 234, 0.16)"
            status_borda = "rgba(168, 85, 247, 0.35)"

        st.write("")
        col_pts, col_previa = st.columns([1.2, 1.8], gap="medium")

        with col_pts:
            with st.container(border=True, height=235):
                st.markdown(
                    f"""
                    <div style="display: flex; flex-direction: column; justify-content: space-between; height: 124px; margin-bottom: 0.75rem;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <div class="text-secondary small fw-semibold">Pontos Disponíveis</div>
                                <div class="bs-stat-number">{pontos_restantes}</div>
                            </div>
                            <div class="text-secondary small text-end" style="max-width: 170px;">
                                Base 1 + 4 pontos (máx. 3; até um 0).
                            </div>
                        </div>
                        <div style="background: {status_bg}; border: 1px solid {status_borda}; color: {status_cor}; border-radius: 12px; padding: 0.45rem 0.75rem; font-size: 0.78rem; font-weight: 600;">
                            {status_texto}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("Resetar Atributos", key="btn_reset_attr", type="secondary", use_container_width=True):
                    st.session_state.novos_atributos = {
                        "agilidade": 1,
                        "forca": 1,
                        "intelecto": 1,
                        "presenca": 1,
                        "vigor": 1,
                    }
                    st.rerun()

        with col_previa:
            classe_obj = CLASSES_INFO[st.session_state.nova_classe]
            pv_previa = classe_obj["pv_base"] + valores_atuais["vigor"]
            pe_previa = classe_obj["pe_base"] + valores_atuais["presenca"]
            san_previa = classe_obj["san_base"]
            defesa_previa = 10 + valores_atuais["agilidade"]

            with st.container(border=True, height=235):
                st.markdown(
                    f"""
                    <div style="display: flex; flex-direction: column; justify-content: space-between; height: 186px;">
                        <div style="display: flex; justify-content: space-between; align-items: center; gap: 0.5rem;">
                            <span class="text-white fw-bold small text-truncate">Prévia Inicial • {st.session_state.novo_nome}</span>
                            <span class="bs-pill-badge" style="flex-shrink: 0;">{st.session_state.nova_classe} • {st.session_state.nova_origem}</span>
                        </div>
                        <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.75rem; height: 138px;">
                            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 16px; background: rgba(11, 8, 18, 0.82); border: 1px solid rgba(168,85,247,0.25);">
                                <div class="text-secondary fw-bold" style="font-size: 0.72rem; letter-spacing: 0.05em; margin-bottom: 0.3rem;">PV</div>
                                <div class="fw-bold text-white" style="font-size: 1.7rem; line-height: 1;">{pv_previa}</div>
                            </div>
                            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 16px; background: rgba(11, 8, 18, 0.82); border: 1px solid rgba(168,85,247,0.25);">
                                <div class="text-secondary fw-bold" style="font-size: 0.72rem; letter-spacing: 0.05em; margin-bottom: 0.3rem;">PE</div>
                                <div class="fw-bold text-white" style="font-size: 1.7rem; line-height: 1;">{pe_previa}</div>
                            </div>
                            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 16px; background: rgba(11, 8, 18, 0.82); border: 1px solid rgba(168,85,247,0.25);">
                                <div class="text-secondary fw-bold" style="font-size: 0.72rem; letter-spacing: 0.05em; margin-bottom: 0.3rem;">SAN</div>
                                <div class="fw-bold text-white" style="font-size: 1.7rem; line-height: 1;">{san_previa}</div>
                            </div>
                            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 16px; background: rgba(11, 8, 18, 0.82); border: 1px solid rgba(168,85,247,0.25);">
                                <div class="text-secondary fw-bold" style="font-size: 0.72rem; letter-spacing: 0.05em; margin-bottom: 0.3rem;">DEFESA</div>
                                <div class="fw-bold text-white" style="font-size: 1.7rem; line-height: 1;">{defesa_previa}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.write("")
        col_v4, col_esp4, col_fin = st.columns([1.2, 2.2, 1.8])
        with col_v4:
            if st.button("Voltar para Classe", key="btn_voltar_et4", type="secondary", use_container_width=True):
                st.session_state.etapa_criacao = 3
                st.rerun()
        with col_fin:
            if st.button(
                "Finalizar e Abrir Ficha",
                type="primary",
                use_container_width=True,
                disabled=bool(erros_validacao),
            ):
                origem_obj = ORIGENS[st.session_state.nova_origem]
                classe_obj = CLASSES_INFO[st.session_state.nova_classe]

                payload = {
                    "nome": st.session_state.novo_nome,
                    "icone_base64": st.session_state.novo_icone_b64,
                    "origem": st.session_state.nova_origem,
                    "origem_poder": origem_obj["poder"],
                    "origem_poder_desc": origem_obj["poder_desc"],
                    "pericias_origem": origem_obj["pericias"],
                    "classe": st.session_state.nova_classe,
                    "classe_habilidades": classe_obj["poderes_5"],
                    "agilidade": valores_atuais["agilidade"],
                    "forca": valores_atuais["forca"],
                    "intelecto": valores_atuais["intelecto"],
                    "presenca": valores_atuais["presenca"],
                    "vigor": valores_atuais["vigor"],
                }
                post_res = api_post(API_BASE, payload)
                if post_res.status_code == 201:
                    ficha_criada = post_res.json()
                    st.session_state.ficha_ativa_id = ficha_criada["id"]
                    st.session_state.modo_tela = "ficha"
                    st.session_state.etapa_criacao = 1
                    st.session_state.novo_nome = ""
                    st.session_state.novo_icone_b64 = ""
                    st.session_state.novos_atributos = {
                        "agilidade": 1,
                        "forca": 1,
                        "intelecto": 1,
                        "presenca": 1,
                        "vigor": 1,
                    }
                    st.rerun()
                else:
                    erro_msg = post_res.json().get("erro", "Erro ao salvar a ficha no banco de dados.")
                    st.error(erro_msg)