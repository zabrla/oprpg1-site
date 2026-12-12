import streamlit as st
import base64
from dados import API_BASE, ORIGENS, CLASSES_INFO
from api_client import api_post

def renderizar_criacao():
    st.title("Criação de Agente - Ordem Paranormal RPG")

    cols_nav = st.columns(4)
    cols_nav[0].markdown(f"**{'🟢' if st.session_state.etapa_criacao == 1 else '⚪'} Etapa 1: Identidade**")
    cols_nav[1].markdown(f"**{'🟢' if st.session_state.etapa_criacao == 2 else '⚪'} Etapa 2: Origem**")
    cols_nav[2].markdown(f"**{'🟢' if st.session_state.etapa_criacao == 3 else '⚪'} Etapa 3: Classe**")
    cols_nav[3].markdown(f"**{'🟢' if st.session_state.etapa_criacao == 4 else '⚪'} Etapa 4: Atributos**")
    st.divider()

    if st.session_state.etapa_criacao == 1:
        st.subheader("Etapa 1: Identidade do Agente")
        nome_input = st.text_input("Nome do Agente *", value=st.session_state.novo_nome, placeholder="Ex: Arthur Cervero")

        imagem_upload = st.file_uploader("Ícone da Ficha (Opcional)", type=["png", "jpg", "jpeg"])
        if imagem_upload is not None:
            bytes_img = imagem_upload.getvalue()
            st.session_state.novo_icone_b64 = base64.b64encode(bytes_img).decode("utf-8")
            st.image(bytes_img, width=120, caption="Prévia do Ícone")
        elif st.session_state.novo_icone_b64:
            st.image(base64.b64decode(st.session_state.novo_icone_b64), width=120, caption="Ícone Atual")

        st.write("")
        if st.button("Próxima Etapa: Origens ->", type="primary"):
            if not nome_input.strip():
                st.error("O campo Nome é obrigatório.")
            else:
                st.session_state.novo_nome = nome_input.strip()
                st.session_state.etapa_criacao = 2
                st.rerun()

    elif st.session_state.etapa_criacao == 2:
        st.subheader("Etapa 2: Escolha sua Origem")

        for nome_origem, dados_origem in ORIGENS.items():
            selecionada = st.session_state.nova_origem == nome_origem
            titulo_expander = f":green[**{nome_origem}**]" if selecionada else nome_origem
            with st.expander(titulo_expander):
                if selecionada:
                    st.success(dados_origem["descricao"])
                else:
                    st.write(dados_origem["descricao"])
                st.markdown(f"**Perícias Treinadas:** {', '.join(dados_origem['pericias'])}")
                st.markdown(f"**Poder de Origem — {dados_origem['poder']}:** {dados_origem['poder_desc']}")
                if selecionada:
                    st.button("Selecionada", key=f"btn_orig_{nome_origem}", type="primary", disabled=True)
                else:
                    if st.button(f"Selecionar {nome_origem}", key=f"btn_orig_{nome_origem}"):
                        st.session_state.nova_origem = nome_origem
                        st.rerun()

        st.divider()
        col_voltar, col_avancar = st.columns([1, 1])
        with col_voltar:
            if st.button("<- Voltar para Etapa 1"):
                st.session_state.etapa_criacao = 1
                st.rerun()
        with col_avancar:
            if st.button("Próxima Etapa: Classe ->", type="primary"):
                st.session_state.etapa_criacao = 3
                st.rerun()

    elif st.session_state.etapa_criacao == 3:
        st.subheader("Etapa 3: Escolha sua Classe")
        st.caption("Compare as classes abaixo antes de seguir para os atributos.")

        col_c1, col_c2 = st.columns(2)
        col_c3, col_c4 = st.columns(2)
        colunas_classes = [col_c1, col_c2, col_c3, col_c4]

        for idx, (nome_classe, info_classe) in enumerate(CLASSES_INFO.items()):
            selecionada = st.session_state.nova_classe == nome_classe
            with colunas_classes[idx]:
                with st.container(border=True):
                    if selecionada:
                        st.success(f"### :green[{nome_classe}]")
                    else:
                        st.markdown(f"### {nome_classe}")

                    st.write(info_classe["descricao"])
                    st.markdown(f"**PV:** {info_classe['pv']}")
                    st.markdown(f"**PE:** {info_classe['pe']}")
                    st.markdown(f"**SAN:** {info_classe['san']}")
                    st.markdown(f"**Perícias:** {info_classe['pericias']}")
                    st.markdown(f"**Proficiências:** {info_classe['proficiencias']}")

                    st.markdown("---")
                    st.markdown("**Habilidades de Classe:**")
                    for hab in info_classe["poderes_5"]:
                        st.markdown(f"- **{hab['nome']}:** {hab['desc']}")

                    st.write("")
                    if selecionada:
                        st.button("Selecionada", key=f"sel_cls_{nome_classe}", type="primary", use_container_width=True, disabled=True)
                    else:
                        if st.button(f"Escolher {nome_classe}", key=f"sel_cls_{nome_classe}", use_container_width=True):
                            st.session_state.nova_classe = nome_classe
                            st.rerun()

        st.divider()
        col_v3, col_av3 = st.columns([1, 1])
        with col_v3:
            if st.button("<- Voltar para Etapa 2"):
                st.session_state.etapa_criacao = 2
                st.rerun()
        with col_av3:
            if st.button("Próxima Etapa: Atributos ->", type="primary"):
                st.session_state.etapa_criacao = 4
                st.rerun()

    elif st.session_state.etapa_criacao == 4:
        st.subheader("Etapa 4: Distribuição de Atributos (Nível 1 / NEX 5%)")
        st.caption(
            "Todos os atributos começam em **1** e você tem **4 pontos** para distribuir. "
            "Você pode reduzir **um** atributo para **0** para ganhar **+1 ponto** extra. "
            "O valor máximo de qualquer atributo no nível 1 é **3**."
        )

        atributos_definicoes = [
            ("agilidade", "Agilidade (AGI)", "Coordenação motora, velocidade de reação e destreza."),
            ("forca", "Força (FOR)", "Potência muscular e capacidade atlética."),
            ("intelecto", "Intelecto (INT)", "Raciocínio, memória, educação e perícias."),
            ("presenca", "Presença (PRE)", "Sentidos, força de vontade, habilidades sociais e PE."),
            ("vigor", "Vigor (VIG)", "Saúde, resistência física e Pontos de Vida."),
        ]

        cols_attr_dist = st.columns(5)
        valores_atuais = {}

        for idx, (chave, titulo_attr, desc_attr) in enumerate(atributos_definicoes):
            with cols_attr_dist[idx]:
                with st.container(border=True):
                    st.markdown(f"**{titulo_attr}**")
                    st.caption(desc_attr)
                    val = st.number_input(
                        titulo_attr,
                        min_value=0,
                        max_value=3,
                        value=st.session_state.novos_atributos[chave],
                        step=1,
                        key=f"dist_{chave}",
                        label_visibility="collapsed"
                    )
                    st.session_state.novos_atributos[chave] = val
                    valores_atuais[chave] = val

        lista_vals = list(valores_atuais.values())
        qtd_zeros = lista_vals.count(0)
        pontos_base_total = 5 + 4
        soma_atual = sum(lista_vals)
        pontos_restantes = pontos_base_total - soma_atual

        st.divider()

        erros_validacao = []
        if qtd_zeros > 1:
            erros_validacao.append("Você reduziu mais de um atributo para 0. Apenas um atributo pode ser reduzido a 0.")
        if any(v > 3 for v in lista_vals):
            erros_validacao.append("Nenhum atributo pode ultrapassar o limite máximo de 3 no nível 1.")
        if pontos_restantes > 0:
            erros_validacao.append(f"Ainda restam **{pontos_restantes}** ponto(s) para distribuir.")
        elif pontos_restantes < 0:
            erros_validacao.append(f"Você ultrapassou o limite em **{abs(pontos_restantes)}** ponto(s). Reduza algum atributo.")

        col_status_pts, col_previa = st.columns([1.2, 1.8])
        with col_status_pts:
            st.metric("Pontos Restantes para Distribuir", pontos_restantes)
            if st.button("Resetar para 1 em tudo"):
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

            st.markdown(f"**Prévia dos Status ({st.session_state.nova_classe}):**")
            p1, p2, p3, p4 = st.columns(4)
            p1.metric("PV Inicial", pv_previa)
            p2.metric("PE Inicial", pe_previa)
            p3.metric("SAN Inicial", san_previa)
            p4.metric("Defesa", defesa_previa)

        if erros_validacao:
            for err in erros_validacao:
                st.warning(err)
        else:
            st.success("Distribuição de atributos válida. Pronto para finalizar a ficha.")

        st.divider()
        col_v4, col_fin = st.columns([1, 2])
        with col_v4:
            if st.button("<- Voltar para Etapa 3"):
                st.session_state.etapa_criacao = 3
                st.rerun()
        with col_fin:
            if st.button(
                "Finalizar e Abrir Ficha do Agente",
                type="primary",
                use_container_width=True,
                disabled=bool(erros_validacao)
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