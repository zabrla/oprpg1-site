import streamlit as st
from dados import (
    API_BASE,
    PERICIAS_INFO,
    ATRIBUTO_MAP,
    GRAUS_TREINO,
    VALOR_PARA_GRAU,
    OPCOES_PROTECAO,
    ORIGENS,
    rolar_teste,
)
from api_client import api_patch, api_delete
from secao_inferior import renderizar_secao_inferior, formatar_lista_mods

def salvar_status_defesas(ficha_id):
    ficha_url = f"{API_BASE}{ficha_id}/"
    payload = {
        "pv_atual": st.session_state[f"pv_{ficha_id}"],
        "pe_atual": st.session_state[f"pe_{ficha_id}"],
        "san_atual": st.session_state[f"san_{ficha_id}"],
        "protecao": st.session_state[f"prot_{ficha_id}"],
        "bonus_defesa": st.session_state[f"bdef_{ficha_id}"],
        "resistencias": st.session_state[f"res_{ficha_id}"],
        "proficiencias": st.session_state[f"prof_{ficha_id}"],
    }
    api_patch(ficha_url, payload)

def salvar_pericia_unica(ficha_id, pericias_base, nome_pericia, veio_origem):
    ficha_url = f"{API_BASE}{ficha_id}/"
    treino_label = st.session_state[f"tr_{ficha_id}_{nome_pericia}"]
    outros_val = int(st.session_state[f"out_{ficha_id}_{nome_pericia}"])
    pericias_atualizadas = dict(pericias_base)
    pericias_atualizadas[nome_pericia] = {
        "treino": GRAUS_TREINO[treino_label],
        "outros": outros_val,
        "origem": veio_origem,
    }
    api_patch(ficha_url, {"pericias": pericias_atualizadas})

def calcular_bonus_melhoria_ataque(melhorias):
    if not isinstance(melhorias, list):
        return 0
    bonus = 0
    for m in melhorias:
        if m.startswith("Certeira") or m.startswith("Alongada"):
            bonus += 2
    return bonus

def renderizar_ficha(ficha):
    ficha_id = ficha["id"]
    ficha_url = f"{API_BASE}{ficha_id}/"
    nome = ficha.get("nome", "Agente Sem Nome")
    iniciais = (nome[:2] if nome else "AG").upper()
    icone_b64 = ficha.get("icone_base64", "")

    if icone_b64:
        src_img = icone_b64 if icone_b64.startswith("data:image") else f"data:image/png;base64,{icone_b64}"
        avatar_html = f'<img src="{src_img}" style="width:82px; height:82px; object-fit:cover; border-radius:50%; border:2px solid #a855f7; box-shadow: 0 0 16px rgba(168,85,247,0.45);" />'
    else:
        avatar_html = f'<div style="width:82px; height:82px; border-radius:50%; background:linear-gradient(135deg,#9333ea,#4c1d95); display:flex; align-items:center; justify-content:center; font-size:1.5rem; font-weight:800; color:#ffffff; border:2px solid #c084fc;">{iniciais}</div>'

    col_head_esq, col_head_dir = st.columns([1.2, 1.8], gap="medium")

    with col_head_esq:
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display: flex; align-items: center; gap: 1rem; height: 108px;">
                    <div style="flex-shrink: 0;">{avatar_html}</div>
                    <div style="min-width: 0; flex: 1;">
                        <span class="bs-pill-badge mb-1">{ficha['classe']} • NEX {ficha['nex']}%</span>
                        <h3 class="text-white fw-bold mb-1 text-truncate">{nome}</h3>
                        <div class="text-secondary small text-truncate">
                            Origem: <strong class="text-white">{ficha['origem']}</strong> • Limite PE/turno: <strong class="text-white">{ficha['limite_pe']}</strong>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            if not st.session_state.confirmar_exclusao:
                if st.button("Apagar Ficha", key=f"del_btn_{ficha_id}", type="secondary", use_container_width=True):
                    st.session_state.confirmar_exclusao = True
                    st.rerun()
            else:
                c_s, c_n = st.columns(2, gap="small")
                if c_s.button("Confirmar Exclusão", type="primary", key=f"conf_del_{ficha_id}", use_container_width=True):
                    api_delete(ficha_url)
                    st.session_state.confirmar_exclusao = False
                    st.session_state.ficha_ativa_id = None
                    st.session_state.modo_tela = "agentes"
                    st.rerun()
                if c_n.button("Cancelar", type="secondary", key=f"canc_del_{ficha_id}", use_container_width=True):
                    st.session_state.confirmar_exclusao = False
                    st.rerun()

    with col_head_dir:
        with st.container(border=True):
            atributos_header = [
                ("AGI", "Agilidade", ficha["agilidade"]),
                ("FOR", "Força", ficha["forca"]),
                ("INT", "Intelecto", ficha["intelecto"]),
                ("PRE", "Presença", ficha["presenca"]),
                ("VIG", "Vigor", ficha["vigor"]),
            ]
            cols_attr_h = st.columns(5, gap="small")
            for idx, (sigla, nome_attr, val_attr) in enumerate(atributos_header):
                with cols_attr_h[idx]:
                    st.markdown(
                        f"""
                        <div style="text-align: center; border-radius: 14px; padding: 0.45rem 0.25rem; margin-bottom: 0.35rem; background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.25);">
                            <div class="text-secondary fw-bold" style="font-size: 0.72rem;">{sigla}</div>
                            <div class="text-white fw-bold" style="font-size: 1.45rem; line-height: 1.2;">{val_attr}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if st.button("Rolar", key=f"roll_h_{sigla}_{ficha_id}", type="secondary", use_container_width=True, help=f"Rolar {nome_attr}"):
                        dados, _, total, desv = rolar_teste(val_attr, 0)
                        st.session_state.ultimo_roll_header = {
                            "nome": nome_attr,
                            "dados": dados,
                            "total": total,
                            "desv": desv,
                        }
                        st.rerun()

            if st.session_state.ultimo_roll_header:
                rh = st.session_state.ultimo_roll_header
                obs_desv = " (Desvantagem)" if rh["desv"] else ""
                st.markdown(
                    f"""
                    <div style="background: rgba(147, 51, 234, 0.2); border: 1px solid #a855f7; border-radius: 14px; padding: 0.55rem 1rem; display: flex; justify-content: space-between; align-items: center; height: 48px; margin-top: 0.35rem;">
                        <span class="text-white small"><strong>Teste de {rh['nome']}{obs_desv}:</strong> Dados <code>{rh['dados']}</code></span>
                        <span class="fw-bold" style="font-size: 1.25rem; color: #c084fc;">TOTAL: {rh['total']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div style="border: 1px dashed rgba(168, 85, 247, 0.32); border-radius: 14px; padding: 0.55rem 1rem; display: flex; justify-content: center; align-items: center; height: 48px; margin-top: 0.35rem; color: #94a3b8; font-size: 0.85rem;">
                        Clique em Rolar acima para testar um atributo
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.write("")

    col_esq, col_meio, col_dir = st.columns([1.15, 1.25, 1.6], gap="medium")

    with col_esq:
        with st.container(border=True):
            st.markdown("#### Status & Defesas")

            novo_pv = st.number_input(
                "Pontos de Vida (PV)",
                value=ficha["pv_atual"],
                max_value=ficha["pv_max"],
                key=f"pv_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )
            st.progress(max(0.0, min(1.0, novo_pv / max(1, ficha["pv_max"]))))

            novo_pe = st.number_input(
                "Pontos de Esforço (PE)",
                value=ficha["pe_atual"],
                max_value=ficha["pe_max"],
                key=f"pe_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )
            st.progress(max(0.0, min(1.0, novo_pe / max(1, ficha["pe_max"]))))

            nova_san = st.number_input(
                "Sanidade (SAN)",
                value=ficha["san_atual"],
                max_value=ficha["san_max"],
                key=f"san_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )
            st.progress(max(0.0, min(1.0, nova_san / max(1, ficha["san_max"]))))

            st.write("")
            bloqueio_str = f"RD {ficha['bloqueio']}" if ficha["bloqueio"] > 0 else "-"
            esquiva_str = str(ficha["esquiva"]) if ficha["esquiva"] > ficha["defesa"] else "-"

            st.markdown(
                f"""
                <div style="display: flex; gap: 0.5rem; text-align: center; margin: 0.5rem 0 0.85rem 0;">
                    <div style="flex: 1; border-radius: 14px; padding: 0.55rem 0.25rem; background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.22);">
                        <div class="text-secondary" style="font-size: 0.68rem;">DEFESA</div>
                        <div class="fw-bold text-white" style="font-size: 1.25rem;">{ficha['defesa']}</div>
                    </div>
                    <div style="flex: 1; border-radius: 14px; padding: 0.55rem 0.25rem; background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.22);">
                        <div class="text-secondary" style="font-size: 0.68rem;">BLOQUEIO</div>
                        <div class="fw-bold text-white" style="font-size: 1.25rem;">{bloqueio_str}</div>
                    </div>
                    <div style="flex: 1; border-radius: 14px; padding: 0.55rem 0.25rem; background: rgba(11, 8, 18, 0.78); border: 1px solid rgba(168,85,247,0.22);">
                        <div class="text-secondary" style="font-size: 0.68rem;">ESQUIVA</div>
                        <div class="fw-bold text-white" style="font-size: 1.25rem;">{esquiva_str}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            prot_atual = ficha.get("protecao", "Nenhuma")
            idx_prot = OPCOES_PROTECAO.index(prot_atual) if prot_atual in OPCOES_PROTECAO else 0
            st.selectbox(
                "Proteção Equipada",
                OPCOES_PROTECAO,
                index=idx_prot,
                key=f"prot_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )

            st.number_input(
                "Outros Bônus na Defesa",
                value=int(ficha.get("bonus_defesa", 0)),
                step=1,
                key=f"bdef_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )

            st.text_area(
                "Resistências",
                value=ficha.get("resistencias", ""),
                placeholder="Ex: Balístico 2, Corte 2, Mental 5...",
                height=68,
                key=f"res_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )

            st.text_area(
                "Proficiências",
                value=ficha.get("proficiencias", ""),
                height=68,
                key=f"prof_{ficha_id}",
                on_change=salvar_status_defesas,
                args=(ficha_id,),
            )

    with col_meio:
        with st.container(border=True):
            st.markdown("#### Combate")

            if st.session_state.ultimo_roll_combate:
                rc = st.session_state.ultimo_roll_combate
                st.markdown(
                    f"""
                    <div style="background: rgba(147, 51, 234, 0.22); border: 1px solid #a855f7; border-radius: 14px; padding: 0.6rem 0.9rem; display: flex; justify-content: space-between; align-items: center; height: 58px; margin-bottom: 0.75rem;">
                        <div>
                            <div class="text-white fw-bold" style="font-size: 0.88rem;">{rc['item']} ({rc['pericia']})</div>
                            <div class="text-secondary" style="font-size: 0.78rem;">Dados: <code>{rc['dados']}</code> (base: <b>{rc['dado_escolhido']}</b>) + <b>+{rc['bonus']}</b></div>
                        </div>
                        <div class="fw-bold" style="font-size: 1.45rem; color: #c084fc;">{rc['total']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div style="border: 1px dashed rgba(168, 85, 247, 0.32); border-radius: 14px; padding: 0.6rem 0.9rem; display: flex; justify-content: center; align-items: center; height: 58px; margin-bottom: 0.75rem; color: #94a3b8; font-size: 0.82rem;">
                        Clique em Rolar em um item para testar
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            inventario_atual = ficha.get("inventario", [])
            pericias_salvas = ficha.get("pericias", {})
            origem_atual = ficha.get("origem", "")
            pericias_da_origem = ORIGENS.get(origem_atual, {}).get("pericias", [])
            itens_combate = [(idx, item) for idx, item in enumerate(inventario_atual) if item.get("em_combate")]

            if not itens_combate:
                st.info("Nenhum item ativo em combate. Marque a caixa 'Combate' nos itens desejados na aba Inventário abaixo.")
            else:
                with st.container(height=590, border=False):
                    for idx_item, item in itens_combate:
                        with st.container(border=True):
                            tipo_it = item.get("tipo_item", "Geral")
                            pericia_assoc = item.get("pericia_teste", "")
                            if not pericia_assoc and tipo_it == "Arma":
                                pericia_assoc = "Luta" if item.get("tipo_arma") == "Corpo a Corpo" else "Pontaria"

                            mods_lista = item.get("melhoria", [])
                            mods_str = formatar_lista_mods(mods_lista)
                            bonus_mod_ataque = calcular_bonus_melhoria_ataque(mods_lista) if tipo_it == "Arma" else 0

                            c_cb_tit, c_cb_btn = st.columns([3.2, 1.5], vertical_alignment="center")
                            with c_cb_tit:
                                st.markdown(f"**{item['nome']}** `{tipo_it}`")
                            with c_cb_btn:
                                if pericia_assoc and pericia_assoc in PERICIAS_INFO:
                                    attr_p = PERICIAS_INFO[pericia_assoc]
                                    chave_attr_p, sigla_attr_p = ATRIBUTO_MAP[attr_p]
                                    qtd_d = ficha.get(chave_attr_p, 1)

                                    veio_orig = any(
                                        po == pericia_assoc or (pericia_assoc == "Profissão" and po.startswith("Profissão"))
                                        for po in pericias_da_origem
                                    )
                                    dp = pericias_salvas.get(pericia_assoc, {})
                                    tr_val = dp.get("treino", 5 if veio_orig else 0)
                                    out_val = dp.get("outros", 0)
                                    bonus_p = tr_val + out_val + bonus_mod_ataque

                                    if st.button(f"+{bonus_p} Rolar", key=f"roll_comb_{ficha_id}_{idx_item}", type="primary", use_container_width=True):
                                        dados, escolhido, total, _ = rolar_teste(qtd_d, bonus_p)
                                        st.session_state.ultimo_roll_combate = {
                                            "item": item["nome"],
                                            "pericia": f"{pericia_assoc} ({sigla_attr_p})",
                                            "dados": dados,
                                            "dado_escolhido": escolhido,
                                            "bonus": bonus_p,
                                            "total": total,
                                        }
                                        st.rerun()

                            if tipo_it == "Arma":
                                c_cb1, c_cb2 = st.columns(2)
                                dano_str = item.get("dano") or "-"
                                if item.get("dano_secundario"):
                                    dano_str += f" + {item['dano_secundario']}"
                                if item.get("tipo_dano"):
                                    dano_str += f" ({item['tipo_dano']})"
                                c_cb1.markdown(f"**Dano:** {dano_str}")
                                crit_str = f"{item.get('critico') or '20'} / {item.get('multiplicador') or 'x2'}"
                                c_cb2.markdown(f"**Crítico:** {crit_str}")

                                sub_arma = []
                                if pericia_assoc:
                                    sub_arma.append(f"Teste: {pericia_assoc}")
                                if item.get("alcance"):
                                    sub_arma.append(f"Alcance: {item['alcance']}")
                                if item.get("empunhadura"):
                                    sub_arma.append(item["empunhadura"])
                                if mods_str:
                                    sub_arma.append(f"Melhorias: {mods_str}")
                                if sub_arma:
                                    st.caption(" | ".join(sub_arma))
                            elif tipo_it == "Proteção":
                                st.markdown(f"**Defesa:** +{item.get('defesa_bonus', 0)} | **Melhorias:** {mods_str or '-'}")
                            elif tipo_it == "Munição":
                                st.markdown(f"**Melhorias:** {mods_str or '-'}")
                            elif tipo_it == "Item Amaldiçoado":
                                st.markdown(f"**Elemento:** {item.get('elemento') or '-'} | **Teste:** {pericia_assoc or '-'}")
                            else:
                                sub_g = []
                                if item.get("tag"):
                                    sub_g.append(item["tag"])
                                if pericia_assoc:
                                    sub_g.append(f"Teste: {pericia_assoc}")
                                if mods_str:
                                    sub_g.append(f"Melhorias: {mods_str}")
                                if sub_g:
                                    st.markdown(" | ".join(sub_g))

                            if item.get("detalhes"):
                                st.caption(item["detalhes"])

    with col_dir:
        with st.container(border=True):
            st.markdown("#### Perícias")

            if st.session_state.ultimo_roll_pericia:
                rp = st.session_state.ultimo_roll_pericia
                st.markdown(
                    f"""
                    <div style="background: rgba(147, 51, 234, 0.22); border: 1px solid #a855f7; border-radius: 14px; padding: 0.6rem 0.9rem; display: flex; justify-content: space-between; align-items: center; height: 58px; margin-bottom: 0.75rem;">
                        <div>
                            <div class="text-white fw-bold" style="font-size: 0.9rem;">{rp['pericia']} ({rp['sigla']})</div>
                            <div class="text-secondary" style="font-size: 0.78rem;">Dados: <code>{rp['dados']}</code> (base: <b>{rp['dado_escolhido']}</b>) + Bônus: <b>+{rp['bonus']}</b></div>
                        </div>
                        <div class="fw-bold" style="font-size: 1.45rem; color: #c084fc;">{rp['total']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div style="border: 1px dashed rgba(168, 85, 247, 0.32); border-radius: 14px; padding: 0.6rem 0.9rem; display: flex; justify-content: center; align-items: center; height: 58px; margin-bottom: 0.75rem; color: #94a3b8; font-size: 0.82rem;">
                        Clique no botão de uma perícia para rolar o teste
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            origem_atual = ficha.get("origem", "")
            pericias_da_origem = ORIGENS.get(origem_atual, {}).get("pericias", [])
            pericias_salvas = ficha.get("pericias", {})

            filtro_treino = st.checkbox("Mostrar apenas treinadas", value=False, key=f"filt_p_{ficha_id}")

            h1, h2, h3, h4, h5 = st.columns([2.1, 0.8, 1.9, 1.1, 1.1])
            h1.markdown("**Perícia**")
            h2.markdown("**Attr**")
            h3.markdown("**Treino**")
            h4.markdown("**Outros**")
            h5.markdown("**Total**")

            with st.container(height=520, border=False):
                for nome_pericia, attr_nome in PERICIAS_INFO.items():
                    chave_attr, sigla_attr = ATRIBUTO_MAP[attr_nome]
                    qtd_dados_attr = ficha.get(chave_attr, 1)

                    veio_da_origem = any(
                        po == nome_pericia or (nome_pericia == "Profissão" and po.startswith("Profissão"))
                        for po in pericias_da_origem
                    )

                    dados_p = pericias_salvas.get(nome_pericia, {})
                    treino_atual = dados_p.get("treino", 5 if veio_da_origem else 0)
                    outros_atual = dados_p.get("outros", 0)

                    if filtro_treino and (treino_atual + outros_atual) == 0:
                        continue

                    c1, c2, c3, c4, c5 = st.columns([2.1, 0.8, 1.9, 1.1, 1.1], vertical_alignment="center")

                    with c1:
                        if veio_da_origem:
                            st.markdown(f"**{nome_pericia}** <span style='color:#c084fc; font-size:0.75rem;'>(Orig)</span>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"{nome_pericia}")

                    with c2:
                        st.caption(f"{sigla_attr}")

                    with c3:
                        opcoes_treino = list(GRAUS_TREINO.keys())
                        label_padrao = VALOR_PARA_GRAU.get(treino_atual, "Destreinado (+0)")
                        idx_treino = opcoes_treino.index(label_padrao)
                        treino_sel = st.selectbox(
                            "Treino",
                            opcoes_treino,
                            index=idx_treino,
                            key=f"tr_{ficha_id}_{nome_pericia}",
                            label_visibility="collapsed",
                            on_change=salvar_pericia_unica,
                            args=(ficha_id, pericias_salvas, nome_pericia, veio_da_origem),
                        )
                        valor_treino = GRAUS_TREINO[treino_sel]

                    with c4:
                        valor_outros = st.number_input(
                            "Outros",
                            value=int(outros_atual),
                            step=1,
                            key=f"out_{ficha_id}_{nome_pericia}",
                            label_visibility="collapsed",
                            on_change=salvar_pericia_unica,
                            args=(ficha_id, pericias_salvas, nome_pericia, veio_da_origem),
                        )

                    bonus_total = valor_treino + valor_outros

                    with c5:
                        if st.button(f"+{bonus_total}", key=f"btn_roll_{ficha_id}_{nome_pericia}", type="secondary", use_container_width=True):
                            dados, escolhido, total, _ = rolar_teste(qtd_dados_attr, bonus_total)
                            st.session_state.ultimo_roll_pericia = {
                                "pericia": nome_pericia,
                                "sigla": sigla_attr,
                                "dados": dados,
                                "dado_escolhido": escolhido,
                                "bonus": bonus_total,
                                "total": total,
                            }
                            st.rerun()

    st.write("")
    renderizar_secao_inferior(ficha)