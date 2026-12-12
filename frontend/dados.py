import random

API_BASE = "http://127.0.0.1:8000/api/personagens/"

PERICIAS_INFO = {
    "Acrobacia": "Agilidade",
    "Adestramento": "Presença",
    "Artes": "Presença",
    "Atletismo": "Força",
    "Atualidades": "Intelecto",
    "Ciências": "Intelecto",
    "Crime": "Agilidade",
    "Diplomacia": "Presença",
    "Enganação": "Presença",
    "Fortitude": "Vigor",
    "Furtividade": "Agilidade",
    "Iniciativa": "Agilidade",
    "Intimidação": "Presença",
    "Intuição": "Presença",
    "Investigação": "Intelecto",
    "Luta": "Força",
    "Medicina": "Intelecto",
    "Ocultismo": "Intelecto",
    "Percepção": "Presença",
    "Pilotagem": "Agilidade",
    "Pontaria": "Agilidade",
    "Profissão": "Intelecto",
    "Reflexos": "Agilidade",
    "Religião": "Presença",
    "Sobrevivência": "Intelecto",
    "Tática": "Intelecto",
    "Tecnologia": "Intelecto",
    "Vontade": "Presença",
}

ATRIBUTO_MAP = {
    "Agilidade": ("agilidade", "AGI"),
    "Força": ("forca", "FOR"),
    "Intelecto": ("intelecto", "INT"),
    "Presença": ("presenca", "PRE"),
    "Vigor": ("vigor", "VIG"),
}

GRAUS_TREINO = {
    "Destreinado (+0)": 0,
    "Treinado (+5)": 5,
    "Veterano (+10)": 10,
    "Expert (+15)": 15,
}

VALOR_PARA_GRAU = {
    0: "Destreinado (+0)",
    5: "Treinado (+5)",
    10: "Veterano (+10)",
    15: "Expert (+15)",
}

OPCOES_PROTECAO = [
    "Nenhuma",
    "Proteção Leve",
    "Proteção Pesada",
    "Escudo",
    "Proteção Leve + Escudo",
    "Proteção Pesada + Escudo",
]

CATEGORIAS_ITEM = ["0", "I", "II", "III", "IV"]

TIPOS_ITEM = ["Arma", "Proteção", "Munição", "Geral", "Item Amaldiçoado"]

PROFICIENCIAS_ARMA = ["Armas Simples", "Armas Táticas", "Armas Pesadas"]

TIPOS_ARMA = ["Corpo a Corpo", "Disparo", "Fogo", "Arremesso"]

EMPUNHADURAS_ARMA = ["Leve", "Uma Mão", "Duas Mãos"]

TIPOS_DANO_ARMA = [
    "Balístico",
    "Corte",
    "Impacto",
    "Perfuração",
    "Fogo",
    "Frio",
    "Eletricidade",
    "Químico",
    "Mental",
    "Sangue",
    "Morte",
    "Conhecimento",
    "Energia",
]

ALCANCES_ARMA = ["Pessoal", "Toque", "Curto", "Médio", "Longo", "Extremo"]

TAGS_ITEM_GERAL = [
    "Acessórios",
    "Explosivos",
    "Itens Operacionais",
    "Itens Paranormais",
]

MODIFICACOES_ARMA_CORPO_DISPARO = [
    "Certeira (+2 ataque)",
    "Cruel (+2 dano)",
    "Discreta (+5 ocultar, -1 espaço)",
    "Perigosa (+2 margem de ameaça)",
    "Tática (saca como ação livre)",
]

MODIFICACOES_ARMA_FOGO = [
    "Alongada (+2 ataque)",
    "Calibre Grosso (+1 dado de dano)",
    "Compensador (anula penalidade de rajada)",
    "Discreta (+5 ocultar, -1 espaço)",
    "Ferrolho Automático (torna-se automática)",
    "Mira Laser (+2 margem de ameaça)",
    "Mira Telescópica (aumenta alcance)",
    "Silenciador (-10 Furtividade após atacar)",
    "Tática (saca como ação livre)",
    "Visão de Calor (ignora camuflagem)",
]

MODIFICACOES_MUNICAO = [
    "Dum Dum (+1 multiplicador de crítico)",
    "Explosiva (+2d6 de dano)",
]

MODIFICACOES_PROTECAO = [
    "Antibombas (+5 resistência contra área)",
    "Blindada (RD 5, +1 espaço)",
    "Discreta (+5 ocultar, -1 espaço)",
    "Reforçada (+2 Defesa, +1 espaço)",
]

MODIFICACOES_GERAL = [
    "Aprimorado (bônus em perícia aumenta para +5)",
    "Discreto (+5 ocultar, -1 espaço)",
    "Função Adicional (+2 em perícia adicional)",
    "Instrumental (funciona como kit de perícia)",
    "Bateria Potente (dobra duração/usos elétricos)",
]

CATEGORIAS_HABILIDADE = [
    "Habilidade de Classe",
    "Poder de Combatente",
    "Poder de Especialista",
    "Poder de Ocultista",
    "Poder de Sobrevivente",
    "Poderes Gerais",
    "Trilha",
    "Poder Paranormal",
    "Poder de Origem",
    "Outros",
]

ELEMENTOS_RITUAIS = [
    "Sangue",
    "Morte",
    "Conhecimento",
    "Energia",
    "Medo",
]

CIRCULOS_RITUAIS = ["1º Círculo", "2º Círculo", "3º Círculo", "4º Círculo"]

ORIGENS = {
    "Acadêmico": {
        "descricao": "Você era um pesquisador ou professor universitário. De forma proposital ou não, seus estudos tocaram em assuntos misteriosos e chamaram a atenção da Ordo Realitas.",
        "pericias": ["Ciências", "Investigação"],
        "poder": "Saber é Poder",
        "poder_desc": "Quando faz um teste usando Intelecto, você pode gastar 2 PE para receber +5 nesse teste."
    },
    "Agente de Saúde": {
        "descricao": "Você era um profissional da saúde como um enfermeiro, farmacêutico, médico, psicólogo ou socorrista, treinado no atendimento e cuidado de pessoas.",
        "pericias": ["Intuição", "Medicina"],
        "poder": "Técnica Medicinal",
        "poder_desc": "Sempre que cura um personagem, você adiciona seu Intelecto no total de PV curados."
    },
    "Amnésico": {
        "descricao": "Você perdeu a maior parte da memória. Sabe apenas o próprio nome, ou nem isso. Sua amnésia pode ser resultado de um trauma paranormal ou de um ritual.",
        "pericias": ["Escolha do Mestre 1", "Escolha do Mestre 2"],
        "poder": "Vislumbres do Passado",
        "poder_desc": "Uma vez por sessão, pode fazer um teste de Intelecto (DT 10) para reconhecer pessoas ou lugares familiares. Se passar, recebe 1d4 PE temporários e uma informação útil."
    },
    "Artista": {
        "descricao": "Você era um ator, músico, escritor, dançarino, influenciador... Seu trabalho pode ter sido inspirado por uma experiência paranormal do passado.",
        "pericias": ["Artes", "Enganação"],
        "poder": "Magnum Opus",
        "poder_desc": "Você é famoso por uma de suas obras. Uma vez por missão, pode determinar que um personagem o reconheça e recebe +5 em testes de Presença contra ele."
    },
    "Atleta": {
        "descricao": "Você competia em um esporte individual ou por equipe, como natação ou futebol. Seu alto desempenho pode ter atraído o olhar da Ordem.",
        "pericias": ["Acrobacia", "Atletismo"],
        "poder": "110%",
        "poder_desc": "Quando faz um teste de perícia usando Força ou Agilidade (exceto Luta e Pontaria) você pode gastar 2 PE para receber +5 nesse teste."
    },
    "Chef": {
        "descricao": "Você é um cozinheiro amador ou profissional que se envolveu com o paranormal através de ingredientes ou eventos estranhos em seu trabalho.",
        "pericias": ["Fortitude", "Profissão (Cozinheiro)"],
        "poder": "Ingrediente Secreto",
        "poder_desc": "Em cenas de interlúdio, ao fazer a ação alimentar-se para cozinhar um prato especial, você e o grupo recebem o benefício de dois pratos."
    },
    "Criminoso": {
        "descricao": "Você vivia uma vida fora da lei, seja como mero batedor de carteiras, seja como membro de uma facção criminosa, até cruzar com algo paranormal.",
        "pericias": ["Crime", "Furtividade"],
        "poder": "O Crime Compensa",
        "poder_desc": "No final de uma missão, escolha um item encontrado. Na próxima missão, você pode incluí-lo no inventário sem contar no limite de itens por patente."
    },
    "Cultista Arrependido": {
        "descricao": "Você fez parte de um culto paranormal. Algo abriu seus olhos e agora você luta pelo lado certo — embora carregue traços de sua vida pregressa.",
        "pericias": ["Ocultismo", "Religião"],
        "poder": "Traços do Outro Lado",
        "poder_desc": "Você possui um poder paranormal à sua escolha. Porém, começa o jogo com metade da Sanidade normal para sua classe."
    },
    "Desgarrado": {
        "descricao": "Você não vivia de acordo com as normas da sociedade, vivendo como eremita ou nas ruas, o que o deixou mais resistente.",
        "pericias": ["Fortitude", "Sobrevivência"],
        "poder": "Calejado",
        "poder_desc": "Você recebe +1 PV para cada 5% de NEX."
    },
    "Engenheiro": {
        "descricao": "Você é um profissional especializado em projetar, construir e manter estruturas, máquinas ou sistemas complexos.",
        "pericias": ["Profissão", "Tecnologia"],
        "poder": "Ferramentas Favoritas",
        "poder_desc": "Um item a sua escolha (exceto armas) conta como uma categoria abaixo para você."
    },
    "Executivo": {
        "descricao": "Você trabalhava em uma grande corporação, lidando com negociações, gestão de equipes e burocracia de alto nível.",
        "pericias": ["Diplomacia", "Profissão"],
        "poder": "Processo Otimizado",
        "poder_desc": "Sempre que faz um teste de perícia durante um teste estendido, ou ação para revisar documentos, pode pagar 2 PE para receber +5 nesse teste."
    },
    "Investigador": {
        "descricao": "Você era um investigador do governo, como um perito forense ou policial federal, ou privado, como um detetive particular.",
        "pericias": ["Investigação", "Percepção"],
        "poder": "Faro para Pistas",
        "poder_desc": "Uma vez por cena, quando fizer um teste para procurar pistas, você pode gastar 1 PE para receber +5 nesse teste."
    },
    "Lutador": {
        "descricao": "Você pratica uma arte marcial ou esporte de luta, ou cresceu em um bairro perigoso onde aprendeu briga de rua.",
        "pericias": ["Luta", "Reflexos"],
        "poder": "Mão Pesada",
        "poder_desc": "Você recebe +2 em rolagens de dano com ataques corpo a corpo."
    },
    "Magnata": {
        "descricao": "Você possui muito dinheiro ou patrimônio, sendo herdeiro de uma família antiga ou criador de uma empresa de sucesso.",
        "pericias": ["Diplomacia", "Pilotagem"],
        "poder": "Patrocinador da Ordem",
        "poder_desc": "Seu limite de crédito é sempre considerado um acima do atual."
    },
    "Mercenário": {
        "descricao": "Você é um soldado de aluguel, que trabalha sozinho ou como parte de alguma organização que vende serviços militares.",
        "pericias": ["Iniciativa", "Intimidação"],
        "poder": "Posição de Combate",
        "poder_desc": "No primeiro turno de cada cena de ação, você pode gastar 2 PE para receber uma ação de movimento adicional."
    },
    "Militar": {
        "descricao": "Você serviu em uma força militar, como o exército ou a marinha, tornando-se um perito no uso de armas de fogo.",
        "pericias": ["Pontaria", "Tática"],
        "poder": "Para Bellum",
        "poder_desc": "Você recebe +2 em rolagens de dano com armas de fogo."
    },
    "Operário": {
        "descricao": "Pedreiro, industriário, operador de máquinas em uma fábrica… Você passou parte da vida em um emprego braçal.",
        "pericias": ["Fortitude", "Profissão"],
        "poder": "Ferramenta de Trabalho",
        "poder_desc": "Escolha uma arma simples ou tática usada como ferramenta em sua profissão. Você sabe usá-la e recebe +1 em ataque, dano e margem de ameaça com ela."
    },
    "Policial": {
        "descricao": "Você fez parte de uma força de segurança pública, civil ou militar, e sobreviveu a um caso paranormal.",
        "pericias": ["Percepção", "Pontaria"],
        "poder": "Patrulha",
        "poder_desc": "Você recebe +2 em Defesa."
    },
    "Religioso": {
        "descricao": "Você é devoto ou sacerdote de uma fé e se dedica a auxiliar pessoas com problemas espirituais.",
        "pericias": ["Religião", "Vontade"],
        "poder": "Acalentar",
        "poder_desc": "Você recebe +5 em testes de Religião para acalmar. Ao acalmar uma pessoa, ela recupera 1d6 + Presença pontos de Sanidade."
    },
    "Servidor Público": {
        "descricao": "Você possuía um cargo em algum órgão do governo, lidando com administração, atendimento ou serviços essenciais.",
        "pericias": ["Intuição", "Vontade"],
        "poder": "Espírito Cívico",
        "poder_desc": "Sempre que faz um teste para ajudar, você pode gastar 1 PE para aumentar o bônus concedido em +2."
    },
    "Teórico da Conspiração": {
        "descricao": "A humanidade nunca pisou na lua. Reptilianos ocupam cargos importantes. Você sempre soube que algo oculto estava acontecendo.",
        "pericias": ["Investigação", "Ocultismo"],
        "poder": "Eu Já Sabia",
        "poder_desc": "Você não se abala com entidades ou anomalias. Recebe resistência a dano mental igual ao seu Intelecto."
    },
    "T.I.": {
        "descricao": "Programador, engenheiro de software ou especialista em segurança da informação que descobriu rastros digitais do Outro Lado.",
        "pericias": ["Investigação", "Tecnologia"],
        "poder": "Motor de Busca",
        "poder_desc": "A critério do mestre, sempre que tiver acesso a internet, pode gastar 2 PE para substituir um teste de perícia qualquer por um teste de Tecnologia."
    },
    "Trabalhador Rural": {
        "descricao": "Você trabalhou no campo, em fazendas ou áreas isoladas, acostumado a lidar com animais e a natureza selvagem.",
        "pericias": ["Adestramento", "Sobrevivência"],
        "poder": "Desbravador",
        "poder_desc": "Quando faz um teste de Adestramento ou Sobrevivência, pode gastar 2 PE para receber +5 nesse teste. Além disso, não sofre penalidade de deslocamento por terreno difícil."
    },
    "Trambiqueiro": {
        "descricao": "Uma vida digna exige muito trabalho, então você sempre preferiu viver de golpes, trapaças e lábia.",
        "pericias": ["Crime", "Enganação"],
        "poder": "Impostor",
        "poder_desc": "Uma vez por cena, você pode gastar 2 PE para substituir um teste de perícia qualquer por um teste de Enganação."
    },
    "Universitário": {
        "descricao": "Você era aluno de uma faculdade e teve contato com o paranormal durante pesquisas ou eventos no campus.",
        "pericias": ["Atualidades", "Investigação"],
        "poder": "Dedicação",
        "poder_desc": "Você recebe +1 PE, e mais 1 PE adicional a cada NEX ímpar (15%, 25%...). Além disso, seu limite de PE por turno aumenta em 1."
    },
    "Vítima": {
        "descricao": "Em algum momento de sua vida você foi vítima de um evento traumático envolvendo o paranormal, mas sobreviveu.",
        "pericias": ["Reflexos", "Vontade"],
        "poder": "Cicatrizes Psicológicas",
        "poder_desc": "Você recebe +1 de Sanidade para cada 5% de NEX."
    }
}

CLASSES_INFO = {
    "Combatente": {
        "descricao": "Treinado para lutar com todo tipo de armas, e com a força e a coragem para encarar os perigos de frente. É o agente que assume a linha de frente na luta contra o Outro Lado.",
        "pv_base": 20,
        "pe_base": 2,
        "san_base": 12,
        "pv": "20 + Vigor (+4 PV por NEX)",
        "pe": "2 + Presença (+2 PE por NEX)",
        "san": "12 (+3 SAN por NEX)",
        "pericias": "Luta ou Pontaria, Fortitude ou Reflexos, mais 1 + Intelecto.",
        "proficiencias": "Armas simples, armas táticas e proteções leves.",
        "poderes_5": [
            {
                "nome": "Ataque Especial",
                "desc": "Quando faz um ataque, você pode gastar 2 PE para receber +5 no teste de ataque ou na rolagem de dano."
            }
        ]
    },
    "Especialista": {
        "descricao": "Com conhecimento, esperteza e lábia, este agente é focado em resolver problemas diversos, investigar pistas e apoiar a equipe com versatilidade.",
        "pv_base": 16,
        "pe_base": 3,
        "san_base": 16,
        "pv": "16 + Vigor (+3 PV por NEX)",
        "pe": "3 + Presença (+3 PE por NEX)",
        "san": "16 (+4 SAN por NEX)",
        "pericias": "7 + Intelecto perícias à sua escolha.",
        "proficiencias": "Armas simples e proteções leves.",
        "poderes_5": [
            {
                "nome": "Eclético",
                "desc": "Quando faz um teste de uma perícia, você pode gastar 2 PE para receber os benefícios de ser treinado nesta perícia."
            },
            {
                "nome": "Perito",
                "desc": "Escolha duas perícias treinadas (exceto Luta e Pontaria). Ao fazer um teste delas, pode gastar 2 PE para somar +1d6 no resultado."
            }
        ]
    },
    "Ocultista": {
        "descricao": "Um estudioso do paranormal que busca entender os mistérios dos elementos e usá-los a seu favor através de rituais — sabendo que todo poder tem um preço.",
        "pv_base": 12,
        "pe_base": 4,
        "san_base": 20,
        "pv": "12 + Vigor (+2 PV por NEX)",
        "pe": "4 + Presença (+4 PE por NEX)",
        "san": "20 (+5 SAN por NEX)",
        "pericias": "Ocultismo e Vontade, mais 3 + Intelecto.",
        "proficiencias": "Armas simples.",
        "poderes_5": [
            {
                "nome": "Escolhido pelo Outro Lado",
                "desc": "Você pode lançar rituais de 1º círculo e começa com três rituais de 1º círculo à sua escolha."
            }
        ]
    },
    "Sobrevivente": {
        "descricao": "Pessoa comum envolvida em ameaças de terror e sobrevivência, evoluindo por estágios em vez de NEX com foco em cautela, improviso e resistência.",
        "pv_base": 8,
        "pe_base": 2,
        "san_base": 8,
        "pv": "8 + Vigor (+2 PV por estágio)",
        "pe": "2 + Presença (+1 PE por estágio)",
        "san": "8 (+2 SAN por estágio)",
        "pericias": "Definidas pela origem e pelo histórico do sobrevivente.",
        "proficiencias": "Varia conforme a origem e o histórico.",
        "poderes_5": [
            {
                "nome": "Empenho",
                "desc": "Quando faz um teste de perícia, você pode gastar 1 PE para receber +2 nesse teste."
            },
            {
                "nome": "Cicatrizado",
                "desc": "No 5º estágio, escolhe um elemento de perigo paranormal (-1D em testes contra ele) e pode sacrificar 1 PV ou 1 PE permanentemente como reação."
            }
        ]
    }
}

def rolar_teste(qtd_dados, bonus):
    if qtd_dados > 0:
        dados = [random.randint(1, 20) for _ in range(qtd_dados)]
        maior = max(dados)
        return dados, maior, maior + bonus, False
    else:
        dados = [random.randint(1, 20) for _ in range(2)]
        menor = min(dados)
        return dados, menor, menor + bonus, True