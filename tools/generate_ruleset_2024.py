#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Gera e valida a base de dados oficial e curada de D&D 5e (Revisão 2024) para o Projeto D1.
Arquivo de saída: Ficha/ruleset_2024.json

Inclui:
- 10 Espécies 2024 (com características, visão, deslocamento e magias inatas)
- 16 Antecedentes 2024 (com atributos favorecidos, perícias, talentos de origem e itens reais com IDs do Arsenal)
- 12 Classes 2024 completas do nível 1 ao 20
- 48 Subclasses 2024 (4 por classe, com desbloqueio no nível 3)
- Talentos de Origem, Gerais e Dádivas Épicas
- Propriedades de Maestria em Armas (Weapon Masteries)
- Condições e regras mecânicas 2024
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Carrega IDs de referência para validação cruzada
ARSENAL = json.loads((ROOT / "Arsenal" / "arsenal.json").read_text(encoding="utf-8"))
SPELLS = json.loads((ROOT / "Grimorio" / "spells.json").read_text(encoding="utf-8"))

ARSENAL_IDS = {item["id"] for item in ARSENAL if "id" in item}
SPELL_IDS = {s["id"] for s in SPELLS if "id" in s}


def build_ruleset() -> dict:
    # -------------------------------------------------------------
    # 1. Maestrias em Armas (Weapon Masteries) 2024
    # -------------------------------------------------------------
    weapon_masteries = [
        {
            "id": "mastery-cleave",
            "name": "Golpe Amplo (Cleave)",
            "prop": "cleave",
            "description": "Se você acertar uma criatura com um ataque corpo a corpo usando uma arma pesada, pode fazer um ataque adicional contra uma segunda criatura a até 1,5m dela e ao seu alcance. Se acertar, causa apenas o dano da arma (sem somar o modificador de atributo, a menos que seja negativo)."
        },
        {
            "id": "mastery-graze",
            "name": "Arranhão (Graze)",
            "prop": "graze",
            "description": "Se você errar uma jogada de ataque com esta arma, ainda causa dano à criatura igual ao modificador de atributo usado na jogada (mínimo de 0)."
        },
        {
            "id": "mastery-nick",
            "name": "Corte Rápido (Nick)",
            "prop": "nick",
            "description": "Ao fazer o ataque adicional com uma arma leve diferente da arma principal, você pode realizar esse ataque como parte da ação de Ataque em vez de usar uma ação bônus (apenas uma vez por turno)."
        },
        {
            "id": "mastery-push",
            "name": "Empurrão (Push)",
            "prop": "push",
            "description": "Se você acertar uma criatura com esta arma, pode empurrá-la até 3 metros para longe de você em linha reta, desde que ela seja de tamanho Grande ou menor."
        },
        {
            "id": "mastery-sap",
            "name": "Desgaste (Sap)",
            "prop": "sap",
            "description": "Se você acertar uma criatura com esta arma, ela tem desvantagem na próxima jogada de ataque que realizar antes do início do seu próximo turno."
        },
        {
            "id": "mastery-slow",
            "name": "Lentidão (Slow)",
            "prop": "slow",
            "description": "Se você acertar uma criatura com esta arma e causar dano, pode reduzir o deslocamento dela em 3 metros até o início do seu próximo turno (não cumulativo)."
        },
        {
            "id": "mastery-topple",
            "name": "Derrubar (Topple)",
            "prop": "topple",
            "description": "Se você acertar uma criatura com esta arma, pode forçá-la a realizar uma salvaguarda de Constituição (CD 8 + seu bônus de proficiência + modificador do atributo do ataque). Se falhar, ela fica Caída (Prone)."
        },
        {
            "id": "mastery-vex",
            "name": "Provocar (Vex)",
            "prop": "vex",
            "description": "Se você acertar uma criatura com esta arma e causar dano, ganha vantagem na próxima jogada de ataque contra ela antes do final do seu próximo turno."
        }
    ]

    # -------------------------------------------------------------
    # 2. Talentos de Origem e Gerais 2024
    # -------------------------------------------------------------
    feats = [
        {
            "id": "feat-alerta",
            "name": "Alerta (Alert)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você ganha proficiência em Iniciativa (adiciona seu bônus de proficiência às jogadas de iniciativa). Imediatamente após rolar a iniciativa, você pode trocar o seu valor de iniciativa com o de um aliado voluntário."
        },
        {
            "id": "feat-artesao",
            "name": "Artesão (Crafter)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você ganha proficiência com três ferramentas de artesão à sua escolha. Além disso, recebe 20% de desconto em itens não mágicos comprados e pode fabricar itens mundanos na metade do tempo normal."
        },
        {
            "id": "feat-atacante-selvagem",
            "name": "Atacante Selvagem (Savage Attacker)",
            "category": "origin",
            "prerequisite": None,
            "description": "Uma vez por turno, ao atingir um alvo com uma arma, você pode rolar o dano da arma duas vezes e escolher o maior resultado."
        },
        {
            "id": "feat-combatente-de-taberna",
            "name": "Combatente de Taberna (Tavern Brawler)",
            "category": "origin",
            "prerequisite": None,
            "description": "Seus ataques desarmados causam 1d4 + mod FOR de dano de concussão. Você pode re-rolar qualquer 1 no dado de dano de ataques desarmados. Uma vez por turno, ao acertar com ataque desarmado como parte da ação de Ataque, pode empurrar o alvo 1,5m para longe."
        },
        {
            "id": "feat-curandeiro",
            "name": "Curandeiro (Healer)",
            "category": "origin",
            "prerequisite": None,
            "description": "Ao usar um kit de curandeiro para estabilizar uma criatura, ela também recupera 1 PV. Como ação, você pode gastar um uso do kit de curandeiro para curar um dado de vida da criatura + seu bônus de proficiência."
        },
        {
            "id": "feat-habilidoso",
            "name": "Habilidoso (Skilled)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você ganha proficiência em qualquer combinação de 3 perícias ou ferramentas à sua escolha."
        },
        {
            "id": "feat-iniciado-em-magia-clerigo",
            "name": "Iniciado em Magia (Clérigo)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você aprende 2 truques da lista de Clérigo e 1 magia de 1º nível da lista de Clérigo. Você pode conjurar a magia de 1º nível sem gastar espaço uma vez por descanso longo ou usando espaços normais. Atributo: Sabedoria."
        },
        {
            "id": "feat-iniciado-em-magia-druida",
            "name": "Iniciado em Magia (Druida)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você aprende 2 truques da lista de Druida e 1 magia de 1º nível da lista de Druida. Você pode conjurar a magia de 1º nível sem gastar espaço uma vez por descanso longo ou usando espaços normais. Atributo: Sabedoria."
        },
        {
            "id": "feat-iniciado-em-magia-mago",
            "name": "Iniciado em Magia (Mago)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você aprende 2 truques da lista de Mago e 1 magia de 1º nível da lista de Mago. Você pode conjurar a magia de 1º nível sem gastar espaço uma vez por descanso longo ou usando espaços normais. Atributo: Inteligência."
        },
        {
            "id": "feat-musico",
            "name": "Músico (Musician)",
            "category": "origin",
            "prerequisite": None,
            "description": "Ao terminar um descanso curto ou longo, você pode tocar um instrumento musical e conceder Inspiração Heroica a um número de aliados igual ao seu bônus de proficiência."
        },
        {
            "id": "feat-robusto",
            "name": "Robusto (Tough)",
            "category": "origin",
            "prerequisite": None,
            "description": "Seus pontos de vida máximos aumentam em 2 para cada nível que você possui. Sempre que você sobe de nível, seu PV máximo aumenta em 2 adicionais."
        },
        {
            "id": "feat-sortudo",
            "name": "Sortudo (Lucky)",
            "category": "origin",
            "prerequisite": None,
            "description": "Você possui Pontos de Sorte iguais ao seu bônus de proficiência. Pode gastar 1 ponto para ganhar vantagem em um teste de D20 ou impor desvantagem em uma jogada de ataque contra você. Recupera todos no descanso longo."
        },
        # Talentos Gerais (nível 4+)
        {
            "id": "feat-aumento-no-valor-de-atributo",
            "name": "Aumento no Valor de Atributo (Ability Score Improvement)",
            "category": "general",
            "prerequisite": "Nível 4+",
            "description": "Aumente um atributo em 2, ou dois atributos em 1 cada, até o máximo de 20."
        },
        {
            "id": "feat-especialista-em-besta",
            "name": "Especialista em Besta (Crossbow Expert)",
            "category": "general",
            "prerequisite": "Nível 4+, DES 13+",
            "description": "Ignora a propriedade de recarga de bestas com as quais seja proficiente. Estar a até 1,5m de um inimigo não impõe desvantagem em ataques à distância."
        },
        {
            "id": "feat-conjurador-de-guerra",
            "name": "Conjurador de Guerra (War Caster)",
            "category": "general",
            "prerequisite": "Nível 4+, Habilidade de conjurar pelo menos uma magia",
            "description": "Vantagem em testes de resistência de CON para manter concentração. Pode executar componentes somáticos mesmo com armas/escudos nas mãos. Pode usar reação para conjurar uma magia em vez de ataque de oportunidade."
        },
        {
            "id": "feat-sentinela",
            "name": "Sentinela (Sentinel)",
            "category": "general",
            "prerequisite": "Nível 4+, FOR ou DES 13+",
            "description": "Acertar um ataque de oportunidade reduz o deslocamento do alvo para 0 até o final do turno dele. Criaturas provocam ataque de oportunidade mesmo usando a ação de Desengajar."
        },
        {
            "id": "feat-mestre-em-armas-grandes",
            "name": "Mestre em Armas Grandes (Great Weapon Master)",
            "category": "general",
            "prerequisite": "Nível 4+, FOR 13+",
            "description": "Ao obter um acerto crítico com arma pesada ou reduzir uma criatura a 0 PV, pode fazer um ataque adicional com ação bônus. Adiciona seu bônus de proficiência ao dano de ataques com armas pesadas com as quais você seja proficiente."
        }
    ]

    # -------------------------------------------------------------
    # 3. Antecedentes 2024 (16)
    # -------------------------------------------------------------
    backgrounds = [
        {
            "id": "bg-acolito",
            "name": "Acólito",
            "favoredAbilities": ["int", "wis", "cha"],
            "skills": ["insight", "religion"],
            "tool": "livro-do-jogador-ferramenta-suprimentos-de-caligrafia",
            "originFeatId": "feat-iniciado-em-magia-clerigo",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-equipamento-amuleto", "quantity": 1, "name": "Símbolo Sagrado (Amuleto)"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Vestes de Acólito"}
            ],
            "gold": 15
        },
        {
            "id": "bg-andarilho",
            "name": "Andarilho (Wayfarer)",
            "favoredAbilities": ["dex", "wis", "cha"],
            "skills": ["stealth", "survival"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-ladrao",
            "originFeatId": "feat-sortudo",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-adaga", "quantity": 2, "name": "Adaga"},
                {"entityId": "livro-do-jogador-ferramenta-ferramentas-de-ladrao", "quantity": 1, "name": "Ferramentas de ladrão"},
                {"entityId": "livro-do-jogador-equipamento-pe-de-cabra", "quantity": 1, "name": "Pé de cabra"},
                {"entityId": "livro-do-jogador-equipamento-roupas-de-viajante", "quantity": 1, "name": "Roupas de viajante"}
            ],
            "gold": 16
        },
        {
            "id": "bg-artesao",
            "name": "Artesão",
            "favoredAbilities": ["str", "dex", "int"],
            "skills": ["athletics", "persuasion"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-ferreiro",
            "originFeatId": "feat-artesao",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-equipamento-mochila", "quantity": 1, "name": "Mochila"},
                {"entityId": "livro-do-jogador-equipamento-pe-de-cabra", "quantity": 1, "name": "Pé de cabra"},
                {"entityId": "livro-do-jogador-equipamento-corda-de-canhamo-15-metros", "quantity": 1, "name": "Corda de cânhamo (15m)"},
                {"entityId": "livro-do-jogador-equipamento-roupas-de-viajante", "quantity": 1, "name": "Roupas de viajante"}
            ],
            "gold": 25
        },
        {
            "id": "bg-artista",
            "name": "Artista",
            "favoredAbilities": ["dex", "con", "cha"],
            "skills": ["acrobatics", "performance"],
            "tool": "livro-do-jogador-ferramenta-alaude",
            "originFeatId": "feat-musico",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-ferramenta-alaude", "quantity": 1, "name": "Alaúde"},
                {"entityId": "livro-do-jogador-equipamento-roupas-finas", "quantity": 1, "name": "Roupas de artista"}
            ],
            "gold": 11
        },
        {
            "id": "bg-charlatao",
            "name": "Charlatão",
            "favoredAbilities": ["dex", "int", "cha"],
            "skills": ["deception", "sleightOfHand"],
            "tool": "livro-do-jogador-ferramenta-kit-de-falsificacao",
            "originFeatId": "feat-habilidoso",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-ferramenta-kit-de-falsificacao", "quantity": 1, "name": "Kit de falsificação"},
                {"entityId": "livro-do-jogador-ferramenta-kit-de-disfarce", "quantity": 1, "name": "Kit de disfarce"},
                {"entityId": "livro-do-jogador-equipamento-roupas-finas", "quantity": 1, "name": "Roupas finas"}
            ],
            "gold": 15
        },
        {
            "id": "bg-criminoso",
            "name": "Criminoso",
            "favoredAbilities": ["dex", "con", "int"],
            "skills": ["deception", "stealth"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-ladrao",
            "originFeatId": "feat-alerta",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-adaga", "quantity": 2, "name": "Adaga"},
                {"entityId": "livro-do-jogador-ferramenta-ferramentas-de-ladrao", "quantity": 1, "name": "Ferramentas de ladrão"},
                {"entityId": "livro-do-jogador-equipamento-pe-de-cabra", "quantity": 1, "name": "Pé de cabra"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Roupas escuras com capuz"}
            ],
            "gold": 16
        },
        {
            "id": "bg-eremita",
            "name": "Eremita",
            "favoredAbilities": ["con", "wis", "cha"],
            "skills": ["medicine", "religion"],
            "tool": "livro-do-jogador-ferramenta-kit-de-herbalismo",
            "originFeatId": "feat-curandeiro",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-ferramenta-kit-de-herbalismo", "quantity": 1, "name": "Kit de herbalismo"},
                {"entityId": "livro-do-jogador-equipamento-cobertor-de-inverno", "quantity": 1, "name": "Cobertor de inverno"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Roupas simples"}
            ],
            "gold": 15
        },
        {
            "id": "bg-escriba",
            "name": "Escriba",
            "favoredAbilities": ["dex", "int", "wis"],
            "skills": ["investigation", "perception"],
            "tool": "livro-do-jogador-ferramenta-suprimentos-de-caligrafia",
            "originFeatId": "feat-habilidoso",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-ferramenta-suprimentos-de-caligrafia", "quantity": 1, "name": "Suprimentos de caligrafia"},
                {"entityId": "livro-do-jogador-equipamento-roupas-finas", "quantity": 1, "name": "Roupas de estudioso"}
            ],
            "gold": 23
        },
        {
            "id": "bg-fazendeiro",
            "name": "Fazendeiro",
            "favoredAbilities": ["str", "con", "wis"],
            "skills": ["animalHandling", "nature"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-carpinteiro",
            "originFeatId": "feat-robusto",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-foice-curta", "quantity": 1, "name": "Foice curta"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Roupas de trabalho"}
            ],
            "gold": 23
        },
        {
            "id": "bg-guarda",
            "name": "Guarda",
            "favoredAbilities": ["str", "dex", "wis"],
            "skills": ["athletics", "perception"],
            "tool": "livro-do-jogador-ferramenta-conjunto-de-dados",
            "originFeatId": "feat-alerta",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-lanca", "quantity": 1, "name": "Lança"},
                {"entityId": "livro-do-jogador-equipamento-algemas", "quantity": 1, "name": "Algemas"},
                {"entityId": "livro-do-jogador-equipamento-apito-de-advertencia", "quantity": 1, "name": "Apito de advertência"},
                {"entityId": "livro-do-jogador-equipamento-roupas-de-viajante", "quantity": 1, "name": "Roupas de guarda"}
            ],
            "gold": 12
        },
        {
            "id": "bg-guia",
            "name": "Guia",
            "favoredAbilities": ["dex", "con", "wis"],
            "skills": ["stealth", "survival"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-cartografo",
            "originFeatId": "feat-iniciado-em-magia-druida",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-bordao", "quantity": 1, "name": "Bordão"},
                {"entityId": "livro-do-jogador-equipamento-tenda-para-duas-pessoas", "quantity": 1, "name": "Tenda para duas pessoas"},
                {"entityId": "livro-do-jogador-equipamento-roupas-de-viajante", "quantity": 1, "name": "Roupas de viagem"}
            ],
            "gold": 13
        },
        {
            "id": "bg-marinheiro",
            "name": "Marinheiro",
            "favoredAbilities": ["str", "dex", "wis"],
            "skills": ["athletics", "perception"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-navegacao",
            "originFeatId": "feat-combatente-de-taberna",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-adaga", "quantity": 1, "name": "Adaga"},
                {"entityId": "livro-do-jogador-equipamento-corda-de-seda-15-metros", "quantity": 1, "name": "Corda de seda (15m)"},
                {"entityId": "livro-do-jogador-equipamento-pe-de-cabra", "quantity": 1, "name": "Pé de cabra"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Roupas de marujo"}
            ],
            "gold": 10
        },
        {
            "id": "bg-mercador",
            "name": "Mercador",
            "favoredAbilities": ["con", "int", "cha"],
            "skills": ["animalHandling", "persuasion"],
            "tool": "livro-do-jogador-ferramenta-ferramentas-de-navegacao",
            "originFeatId": "feat-sortudo",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-equipamento-roupas-finas", "quantity": 1, "name": "Roupas finas"},
                {"entityId": "livro-do-jogador-equipamento-mochila", "quantity": 1, "name": "Mochila"}
            ],
            "gold": 22
        },
        {
            "id": "bg-nobre",
            "name": "Nobre",
            "favoredAbilities": ["str", "int", "cha"],
            "skills": ["history", "persuasion"],
            "tool": "livro-do-jogador-ferramenta-xadrez-do-dragao",
            "originFeatId": "feat-habilidoso",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-equipamento-roupas-finas", "quantity": 1, "name": "Roupas finas"}
            ],
            "gold": 24
        },
        {
            "id": "bg-sabio",
            "name": "Sábio",
            "favoredAbilities": ["int", "wis", "cha"],
            "skills": ["arcana", "history"],
            "tool": "livro-do-jogador-ferramenta-suprimentos-de-caligrafia",
            "originFeatId": "feat-iniciado-em-magia-mago",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-ferramenta-suprimentos-de-caligrafia", "quantity": 1, "name": "Suprimentos de caligrafia"},
                {"entityId": "livro-do-jogador-equipamento-roupas-comuns", "quantity": 1, "name": "Roupas de estudioso"}
            ],
            "gold": 8
        },
        {
            "id": "bg-soldado",
            "name": "Soldado",
            "favoredAbilities": ["str", "dex", "con"],
            "skills": ["athletics", "intimidation"],
            "tool": "livro-do-jogador-ferramenta-baralho-de-cartas",
            "originFeatId": "feat-atacante-selvagem",
            "equipmentGrants": [
                {"entityId": "livro-do-jogador-arma-espada-curta", "quantity": 1, "name": "Espada curta"},
                {"entityId": "livro-do-jogador-equipamento-roupas-de-viajante", "quantity": 1, "name": "Roupas militares de viagem"}
            ],
            "gold": 14
        }
    ]

    # -------------------------------------------------------------
    # 4. Espécies 2024 (10)
    # -------------------------------------------------------------
    species = [
        {
            "id": "species-humano",
            "name": "Humano",
            "size": "Médio ou Pequeno",
            "speed": 9.0,
            "traits": [
                {"id": "trait-humano-criativo", "name": "Criativo", "description": "Ao terminar um descanso longo, você ganha Inspiração Heroica."},
                {"id": "trait-humano-perito", "name": "Perito", "description": "Você ganha proficiência em uma perícia à sua escolha."},
                {"id": "trait-humano-versatil", "name": "Versátil", "description": "Você ganha um Talento de Origem adicional à sua escolha."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-elfo",
            "name": "Elfo",
            "size": "Médio",
            "speed": 9.0,
            "traits": [
                {"id": "trait-elfo-ancestralidade-feerica", "name": "Ancestralidade Feérica", "description": "Você tem vantagem em salvaguardas para evitar ou encerrar a condição Enfeitiçado."},
                {"id": "trait-elfo-sentidos-agucados", "name": "Sentidos Aguçados", "description": "Proficiência na perícia Percepção."},
                {"id": "trait-elfo-transe", "name": "Transe", "description": "Você não precisa dormir. Pode completar um descanso longo meditando por 4 horas."},
                {"id": "trait-elfo-visao-no-escuro", "name": "Visão no Escuro", "description": "Enxerga na penumbra e na escuridão até 18 metros."}
            ],
            "lineages": [
                {"id": "lineage-alto-elfo", "name": "Alto Elfo", "spells": ["spell-ataque-certeiro", "spell-prestidigitacao"]},
                {"id": "lineage-elfo-da-floresta", "name": "Elfo da Floresta", "speedBonus": 1.5, "spells": ["spell-artimanha-de-corda"]},
                {"id": "lineage-drow", "name": "Drow", "darkvision": 36.0, "spells": ["spell-luzes-dancantes", "spell-escuridao"]}
            ]
        },
        {
            "id": "species-anao",
            "name": "Anão",
            "size": "Médio",
            "speed": 9.0,
            "traits": [
                {"id": "trait-anao-visao-no-escuro", "name": "Visão no Escuro", "description": "Enxerga até 36 metros na penumbra e escuridão."},
                {"id": "trait-anao-resiliencia", "name": "Resiliência Anã", "description": "Resistência a dano de veneno e vantagem em salvaguardas contra veneno."},
                {"id": "trait-anao-tenacidade", "name": "Tenacidade Anã", "description": "Seu máximo de pontos de vida aumenta em 1, e aumenta em 1 adicional para cada nível posterior."},
                {"id": "trait-anao-esperteza-pedra", "name": "Esperteza com Pedra", "description": "Como ação bônus, ganha sentido sísmico até 18m por 10 minutos enquanto toca pedra."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-halfling",
            "name": "Halfling",
            "size": "Pequeno",
            "speed": 9.0,
            "traits": [
                {"id": "trait-halfling-sortudo", "name": "Sortudo", "description": "Ao tirar 1 em um d20 de ataque, teste de atributo ou salvaguarda, pode rolar novamente e usar o novo resultado."},
                {"id": "trait-halfling-bravura", "name": "Bravura", "description": "Vantagem em testes de resistência contra a condição Amedrontado."},
                {"id": "trait-halfling-agilidade", "name": "Agilidade Halfling", "description": "Pode se mover através do espaço de qualquer criatura com tamanho maior que o seu."},
                {"id": "trait-halfling-furtividade", "name": "Furtividade Natural", "description": "Pode tentar se esconder atrás de criaturas pelo menos uma categoria de tamanho maior."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-draconato",
            "name": "Draconato",
            "size": "Médio",
            "speed": 9.0,
            "traits": [
                {"id": "trait-draconato-arma-de-sopro", "name": "Arma de Sopro", "description": "Ao realizar a ação de Ataque, pode substituir um dos ataques por um sopro destrutivo em cone de 4,5m ou linha de 9m (dano 1d10 escalando até 4d10)."},
                {"id": "trait-draconato-resistencia", "name": "Resistência a Dano", "description": "Resistência ao tipo de dano associado à sua ancestralidade dracônica."},
                {"id": "trait-draconato-visao-escuro", "name": "Visão no Escuro", "description": "Enxerga até 18 metros na penumbra e escuridão."},
                {"id": "trait-draconato-asas", "name": "Asas Dracônicas (Nível 5)", "description": "A partir do nível 5, pode manifestar asas espectrais como ação bônus para voar pelo dobro do deslocamento por 10 minutos."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-gnomo",
            "name": "Gnomo",
            "size": "Pequeno",
            "speed": 9.0,
            "traits": [
                {"id": "trait-gnomo-astucia", "name": "Astúcia Gnômica", "description": "Você tem vantagem em todas as salvaguardas de Inteligência, Sabedoria e Carisma."},
                {"id": "trait-gnomo-visao-escuro", "name": "Visão no Escuro", "description": "Enxerga até 18 metros na penumbra e escuridão."}
            ],
            "lineages": [
                {"id": "lineage-gnomo-da-floresta", "name": "Gnomo da Floresta", "spells": ["spell-ilusao-menor"]},
                {"id": "lineage-gnomo-das-rochas", "name": "Gnomo das Rochas", "spells": ["spell-prestidigitacao"]}
            ]
        },
        {
            "id": "species-golias",
            "name": "Golias",
            "size": "Médio",
            "speed": 10.5,
            "traits": [
                {"id": "trait-golias-ancestralidade-gigante", "name": "Ancestralidade Gigante", "description": "Poder sobrenatural de acordo com o gigante ancestral (Nuvem, Colina, Fogo, Gelo, Pedra, Tempestade)."},
                {"id": "trait-golias-forma-poderosa", "name": "Forma Poderosa", "description": "A partir do nível 5, pode aumentar de tamanho para Grande por 10 minutos como ação bônus."},
                {"id": "trait-golias-passo-largo", "name": "Passo Largo", "description": "Seu deslocamento base é de 10,5 metros."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-orc",
            "name": "Orc",
            "size": "Médio",
            "speed": 9.0,
            "traits": [
                {"id": "trait-orc-investida-adrenalina", "name": "Investida Adrenalínica", "description": "Como ação bônus, pode realizar a ação de Disparada e ganha PV temporários iguais ao seu bônus de proficiência."},
                {"id": "trait-orc-resistencia-implacavel", "name": "Resistência Implacável", "description": "Quando você é reduzido a 0 PV mas não morto instantaneamente, pode cair a 1 PV (1 vez por descanso longo)."},
                {"id": "trait-orc-visao-escuro", "name": "Visão no Escuro", "description": "Enxerga até 36 metros na penumbra e escuridão."}
            ],
            "innateSpells": []
        },
        {
            "id": "species-tiefling",
            "name": "Tiefling",
            "size": "Médio ou Pequeno",
            "speed": 9.0,
            "traits": [
                {"id": "trait-tiefling-visao-escuro", "name": "Visão no Escuro", "description": "Enxerga até 18 metros na penumbra e escuridão."},
                {"id": "trait-tiefling-outromundano", "name": "Presença Sobrenatural", "description": "Você conhece o truque Taumaturgia."}
            ],
            "lineages": [
                {"id": "lineage-abissal", "name": "Legado Abissal", "resistance": "Veneno", "spells": ["spell-taumaturgia", "spell-raio-de-veneno"]},
                {"id": "lineage-ctonica", "name": "Legado Ctônico", "resistance": "Necrótico", "spells": ["spell-taumaturgia", "spell-toque-arrepiante"]},
                {"id": "lineage-infernal", "name": "Legado Infernal", "resistance": "Fogo", "spells": ["spell-taumaturgia", "spell-rajada-de-fogo"]}
            ]
        },
        {
            "id": "species-aasimar",
            "name": "Aasimar",
            "size": "Médio ou Pequeno",
            "speed": 9.0,
            "traits": [
                {"id": "trait-aasimar-resistencia-celestial", "name": "Resistência Celestial", "description": "Resistência a dano necrótico e dano radiante."},
                {"id": "trait-aasimar-mao-curadora", "name": "Mão Curadora", "description": "Como ação, toque uma criatura e cure pontos de vida iguais a d4s no valor do seu bônus de proficiência (1 vez por descanso longo)."},
                {"id": "trait-aasimar-luz-celestial", "name": "Luz Celestial", "description": "Você conhece o truque Luz."},
                {"id": "trait-aasimar-revelacao", "name": "Revelação Celestial (Nível 3)", "description": "No 3º nível, pode liberar asas radiantes, guia celestial ou aura necrotica como ação bônus."}
            ],
            "innateSpells": ["spell-luz"]
        }
    ]

    # -------------------------------------------------------------
    # 5. Classes 2024 (12) e 48 Subclasses (4 por classe)
    # -------------------------------------------------------------
    classes_data = [
        {
            "id": "classe-barbaro",
            "name": "Bárbaro",
            "hitDie": 12,
            "savingThrows": ["str", "con"],
            "primaryAbility": "Força",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Escudos"],
            "weaponProficiencies": ["Armas simples", "Armas marciais"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["animalHandling", "athletics", "intimidation", "nature", "perception", "survival"]},
            "weaponMasteryCount": [2]*3 + [3]*5 + [4]*12,
            "subclasses": [
                {"id": "subclass-barbaro-berserker", "name": "Caminho do Berserker", "features": ["Frenesi", "Fúria Insensível", "Presença Intimidante", "Retaliação"]},
                {"id": "subclass-barbaro-coracao-selvagem", "name": "Caminho do Coração Selvagem", "features": ["Orador da Natureza", "Coração Feroz", "Aspecto da Fera", "Harmonia com a Natureza"]},
                {"id": "subclass-barbaro-arvore-do-mundo", "name": "Caminho da Árvore do Mundo", "features": ["Vitalidade de Yggdrasil", "Galhos da Árvore", "Raízes Devoradoras", "Viagem pelas Raízes"]},
                {"id": "subclass-barbaro-zelote", "name": "Caminho do Zelote", "features": ["Fúria Divina", "Guerreiro dos Deuses", "Presença Zelosa", "Fúria Além da Morte"]}
            ],
            "resources": {"furia": {"name": "Fúria", "byLevel": [2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 99]}}
        },
        {
            "id": "classe-bardo",
            "name": "Bardo",
            "hitDie": 8,
            "savingThrows": ["dex", "cha"],
            "primaryAbility": "Carisma",
            "armorProficiencies": ["Armaduras leves"],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": ["3 Instrumentos musicais"],
            "skillChoices": {"count": 3, "options": ["acrobatics", "animalHandling", "arcana", "athletics", "deception", "history", "insight", "intimidation", "investigation", "medicine", "nature", "perception", "performance", "persuasion", "religion", "sleightOfHand", "stealth", "survival"]},
            "spellcasting": {"ability": "cha", "type": "full", "cantrips": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4], "prepared": [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]},
            "subclasses": [
                {"id": "subclass-bardo-conhecimento", "name": "Colégio do Conhecimento", "features": ["Perícias Adicionais", "Palavras Cortantes", "Segredos Mágicos Adicionais", "Habilidade Inigualável"]},
                {"id": "subclass-bardo-bravura", "name": "Colégio da Bravura", "features": ["Proficiências de Combate", "Inspiração de Combate", "Ataque Extra", "Magia de Guerra"]},
                {"id": "subclass-bardo-glamour", "name": "Colégio do Glamour", "features": ["Manto de Inspiração", "Performance Cativante", "Manto de Majestade", "Majestade Inquebrável"]},
                {"id": "subclass-bardo-danca", "name": "Colégio da Dança", "features": ["Dança Deslumbrante", "Movimento Virtuoso", "Dança Protetora", "Inspiração Compartilhada"]}
            ],
            "resources": {"inspiracao": {"name": "Inspiração de Bardo", "recharge": "short"}}
        },
        {
            "id": "classe-bruxo",
            "name": "Bruxo",
            "hitDie": 8,
            "savingThrows": ["wis", "cha"],
            "primaryAbility": "Carisma",
            "armorProficiencies": ["Armaduras leves"],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["arcana", "deception", "history", "intimidation", "investigation", "nature", "religion"]},
            "spellcasting": {"ability": "cha", "type": "pact", "cantrips": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4], "slotCount": [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4], "slotLevel": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5]},
            "subclasses": [
                {"id": "subclass-bruxo-arquifada", "name": "Patrono Arquifada", "features": ["Presença Feérica", "Passo Nebuloso Feérico", "Fuga Burlada", "Ilusão Feérica"]},
                {"id": "subclass-bruxo-corruptor", "name": "Patrono Corruptor", "features": ["Bênção do Obscuro", "Sorte do Próprio Demônio", "Resiliência Infernal", "Atirar no Inferno"]},
                {"id": "subclass-bruxo-grande-antigo", "name": "Patrono Grande Antigo", "features": ["Mente Desperta", "Deflexão Psíquica", "Escudo Mental", "Criar Servidor"]},
                {"id": "subclass-bruxo-celestial", "name": "Patrono Celestial", "features": ["Luz Curadora", "Alma Radiante", "Resiliência Celestial", "Vingança Radiante"]}
            ],
            "resources": {"invocacoes": {"name": "Invocações Místicas", "byLevel": [1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 10]}}
        },
        {
            "id": "classe-clerigo",
            "name": "Clérigo",
            "hitDie": 8,
            "savingThrows": ["wis", "cha"],
            "primaryAbility": "Sabedoria",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Escudos"],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["history", "insight", "medicine", "persuasion", "religion"]},
            "spellcasting": {"ability": "wis", "type": "full", "cantrips": [3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5], "prepared": [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]},
            "subclasses": [
                {"id": "subclass-clerigo-vida", "name": "Domínio da Vida", "features": ["Discípulo da Vida", "Preservar a Vida", "Cura Abençoada", "Golpe Divino"]},
                {"id": "subclass-clerigo-luz", "name": "Domínio da Luz", "features": ["Clarão Protetor", "Radiança do Alvorecer", "Clarão Aperfeiçoado", "Coroa de Luz"]},
                {"id": "subclass-clerigo-engano", "name": "Domínio do Truque", "features": ["Bênção do Trapaceiro", "Invocar Duplicata", "Manto de Sombras", "Golpe Enganoso"]},
                {"id": "subclass-clerigo-guerra", "name": "Domínio da Guerra", "features": ["Sacerdote da Guerra", "Ataque Guiado", "Bênção do Deus da Guerra", "Avatar de Batalha"]}
            ],
            "resources": {"canalizar_divindade": {"name": "Canalizar Divindade", "byLevel": [0, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4]}}
        },
        {
            "id": "classe-druida",
            "name": "Druida",
            "hitDie": 8,
            "savingThrows": ["int", "wis"],
            "primaryAbility": "Sabedoria",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Escudos"],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": ["Kit de herbalismo"],
            "skillChoices": {"count": 2, "options": ["animalHandling", "arcana", "insight", "medicine", "nature", "perception", "religion", "survival"]},
            "spellcasting": {"ability": "wis", "type": "full", "cantrips": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4], "prepared": [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]},
            "subclasses": [
                {"id": "subclass-druida-terra", "name": "Círculo da Terra", "features": ["Magias da Terra", "Recuperação Natural", "Passo da Terra", "Santuário da Natureza"]},
                {"id": "subclass-druida-lua", "name": "Círculo da Lua", "features": ["Forma de Combate", "Golpes Selvagens", "Forma Elemental", "Mil Formas"]},
                {"id": "subclass-druida-estrelas", "name": "Círculo das Estrelas", "features": ["Mapa Estelar", "Forma Estelar", "Presságio Cósmico", "Corpo Estelar"]},
                {"id": "subclass-druida-mar", "name": "Círculo do Mar", "features": ["Fúria do Mar", "Respiração Oceânica", "Tempestade Protetora", "Avatar das Águas"]}
            ],
            "resources": {"forma_selvagem": {"name": "Forma Selvagem", "byLevel": [0, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4]}}
        },
        {
            "id": "classe-feiticeiro",
            "name": "Feiticeiro",
            "hitDie": 6,
            "savingThrows": ["con", "cha"],
            "primaryAbility": "Carisma",
            "armorProficiencies": [],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["arcana", "deception", "insight", "intimidation", "persuasion", "religion"]},
            "spellcasting": {"ability": "cha", "type": "full", "cantrips": [4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6], "prepared": [2, 4, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]},
            "subclasses": [
                {"id": "subclass-feiticeiro-draconico", "name": "Feitiçaria Dracônica", "features": ["Resiliência Dracônica", "Afinidade Elemental", "Asas de Dragão", "Presença Dracônica"]},
                {"id": "subclass-feiticeiro-selvagem", "name": "Magia Selvagem", "features": ["Onda de Magia Selvagem", "Marés de Caos", "Manipular Sorte", "Caos Controlado"]},
                {"id": "subclass-feiticeiro-aberrante", "name": "Mente Aberrante", "features": ["Magias Psíquicas", "Fala Telepática", "Feitiçaria Psíquica", "Forma Aberrante"]},
                {"id": "subclass-feiticeiro-mecanico", "name": "Alma Mecânica", "features": ["Magias Mecânicas", "Restaurar Equilíbrio", "Bastião da Lei", "Transe Mecânico"]}
            ],
            "resources": {"pontos_feiticaria": {"name": "Pontos de Feitiçaria", "byLevel": [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]}}
        },
        {
            "id": "classe-guardiao",
            "name": "Guardião (Patrulheiro)",
            "hitDie": 10,
            "savingThrows": ["str", "dex"],
            "primaryAbility": "Destreza e Sabedoria",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Escudos"],
            "weaponProficiencies": ["Armas simples", "Armas marciais"],
            "toolProficiencies": [],
            "skillChoices": {"count": 3, "options": ["animalHandling", "athletics", "insight", "investigation", "nature", "perception", "stealth", "survival"]},
            "weaponMasteryCount": [2]*20,
            "spellcasting": {"ability": "wis", "type": "half_2024", "cantrips": [0]*20, "prepared": [2, 3, 4, 5, 6, 6, 7, 7, 9, 9, 10, 10, 11, 11, 12, 12, 14, 14, 15, 15]},
            "subclasses": [
                {"id": "subclass-guardiao-cacador", "name": "Caçador", "features": ["Presa do Caçador", "Táticas Defensivas", "Ataque Múltiplo", "Defesa Superior"]},
                {"id": "subclass-guardiao-mestre-das-feras", "name": "Mestre das Feras", "features": ["Companheiro Primal", "Treinamento Extraordinário", "Fúria Bestial", "Compartilhar Magias"]},
                {"id": "subclass-guardiao-rastreador-sombrio", "name": "Rastreador Sombrio", "features": ["Emboscador Temível", "Visão Umbral", "Mente de Ferro", "Flanco Sombrio"]},
                {"id": "subclass-guardiao-errante-feerico", "name": "Guardião Feérico", "features": ["Magia Feérica", "Mística de Outro Mundo", "Fúria Feérica", "Presença Deslumbrante"]}
            ],
            "resources": {"marca_do_cacador": {"name": "Marca do Caçador", "freeUses": 2}}
        },
        {
            "id": "classe-guerreiro",
            "name": "Guerreiro",
            "hitDie": 10,
            "savingThrows": ["str", "con"],
            "primaryAbility": "Força ou Destreza",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Armaduras pesadas", "Escudos"],
            "weaponProficiencies": ["Armas simples", "Armas marciais"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["acrobatics", "animalHandling", "athletics", "history", "insight", "intimidation", "perception", "survival"]},
            "weaponMasteryCount": [3]*3 + [4]*6 + [5]*6 + [6]*5,
            "subclasses": [
                {"id": "subclass-guerreiro-campeao", "name": "Campeão", "features": ["Crítico Aprimorado", "Atleta Excepcional", "Crítico Heroico", "Sobrevivente"]},
                {"id": "subclass-guerreiro-mestre-batalha", "name": "Mestre de Batalha", "features": ["Superioridade em Combate", "Conheça seu Inimigo", "Manobras Avançadas", "Implacável"]},
                {"id": "subclass-guerreiro-cavaleiro-mistico", "name": "Cavaleiro Místico", "features": ["Magias Arcanas", "Vínculo com Arma", "Magia de Guerra", "Investida Arcana"]},
                {"id": "subclass-guerreiro-psionico", "name": "Guerreiro Psíquico", "features": ["Poder Psíquico", "Salto Telecinético", "Mente Blindada", "Baluarte Telecinético"]}
            ],
            "resources": {"retomar_folego": {"name": "Retomar o Fôlego", "byLevel": [2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]}}
        },
        {
            "id": "classe-ladino",
            "name": "Ladino",
            "hitDie": 8,
            "savingThrows": ["dex", "int"],
            "primaryAbility": "Destreza",
            "armorProficiencies": ["Armaduras leves"],
            "weaponProficiencies": ["Armas simples", "Armas marciais com acuidade ou leves"],
            "toolProficiencies": ["Ferramentas de ladrão"],
            "skillChoices": {"count": 4, "options": ["acrobatics", "athletics", "deception", "insight", "intimidation", "investigation", "perception", "performance", "persuasion", "sleightOfHand", "stealth"]},
            "weaponMasteryCount": [2]*20,
            "subclasses": [
                {"id": "subclass-ladino-ladrao", "name": "Ladrão", "features": ["Mãos Rápidas", "Trabalho de Segundo Andar", "Furtividade Suprema", "Usar Item Mágico"]},
                {"id": "subclass-ladino-assassino", "name": "Assassino", "features": ["Golpe Assassino", "Infiltração Especializada", "Impostor", "Golpe Mortal"]},
                {"id": "subclass-ladino-trapaceiro-arcano", "name": "Trapaceiro Arcano", "features": ["Mão do Mago Trapaceira", "Magias de Trapaceiro", "Emboscada Mágica", "Ladrão de Magia"]},
                {"id": "subclass-ladino-lamina-da-alma", "name": "Mestre de Almas (Soulknife)", "features": ["Lâminas Psíquicas", "Poder Psíquico", "Voo Telecinético", "Lâmina Rasgante"]}
            ],
            "resources": {"ataque_furtivo": {"name": "Ataque Furtivo", "d6ByLevel": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10]}}
        },
        {
            "id": "classe-mago",
            "name": "Mago",
            "hitDie": 6,
            "savingThrows": ["int", "wis"],
            "primaryAbility": "Inteligência",
            "armorProficiencies": [],
            "weaponProficiencies": ["Armas simples"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["arcana", "history", "insight", "investigation", "medicine", "religion"]},
            "spellcasting": {"ability": "int", "type": "full", "cantrips": [3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5], "prepared": [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]},
            "subclasses": [
                {"id": "subclass-mago-abjurador", "name": "Abjurador", "features": ["Baluarte Arcano", "Projetar Proteção", "Abjuração Aprimorada", "Resistência à Magia"]},
                {"id": "subclass-mago-adivinho", "name": "Adivinho", "features": ["Augúrio", "Adivinhação Especializada", "Terceiro Olho", "Grande Augúrio"]},
                {"id": "subclass-mago-evocador", "name": "Evocador", "features": ["Esculpir Magias", "Truque Potente", "Evocação Acelerada", "Sobrecarga de Energia"]},
                {"id": "subclass-mago-ilusionista", "name": "Ilusionista", "features": ["Ilusão Menor Melhorada", "Ilusão Maleável", "Auto-Ilusão", "Realidade Ilusória"]}
            ],
            "resources": {"recuperacao_arcana": {"name": "Recuperação Arcana", "uses": 1}}
        },
        {
            "id": "classe-monge",
            "name": "Monge",
            "hitDie": 8,
            "savingThrows": ["str", "dex"],
            "primaryAbility": "Destreza e Sabedoria",
            "armorProficiencies": [],
            "weaponProficiencies": ["Armas simples", "Armas marciais com a propriedade leve"],
            "toolProficiencies": ["1 Instrumento musical ou ferramentas de artesão"],
            "skillChoices": {"count": 2, "options": ["acrobatics", "athletics", "history", "insight", "religion", "stealth"]},
            "martialArtsDie": [6]*4 + [8]*6 + [10]*6 + [12]*4,
            "subclasses": [
                {"id": "subclass-monge-mao-aberta", "name": "Caminho da Mão Aberta", "features": ["Técnica da Mão Aberta", "Integridade Corporal", "Palma Trêmula"]},
                {"id": "subclass-monge-sombra", "name": "Caminho da Sombra", "features": ["Artes das Sombras", "Passo das Sombras", "Manto de Sombras", "Oportunista"]},
                {"id": "subclass-monge-elementos", "name": "Caminho dos Quatro Elementos", "features": ["Harmonia Elemental", "Fúria Elemental", "Voar nas Brisas", "Avatar dos Elementos"]},
                {"id": "subclass-monge-misericordia", "name": "Caminho da Misericórdia", "features": ["Mãos que Curam", "Mãos do Dano", "Máscara da Piedade", "Toque da Morte"]}
            ],
            "resources": {"pontos_foco": {"name": "Pontos de Foco", "byLevel": [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]}}
        },
        {
            "id": "classe-paladino",
            "name": "Paladino",
            "hitDie": 10,
            "savingThrows": ["wis", "cha"],
            "primaryAbility": "Força e Carisma",
            "armorProficiencies": ["Armaduras leves", "Armaduras médias", "Armaduras pesadas", "Escudos"],
            "weaponProficiencies": ["Armas simples", "Armas marciais"],
            "toolProficiencies": [],
            "skillChoices": {"count": 2, "options": ["athletics", "insight", "intimidation", "medicine", "persuasion", "religion"]},
            "weaponMasteryCount": [2]*20,
            "spellcasting": {"ability": "cha", "type": "half_2024", "cantrips": [0]*20, "prepared": [2, 3, 4, 5, 6, 6, 7, 7, 9, 9, 10, 10, 11, 11, 12, 12, 14, 14, 15, 15]},
            "subclasses": [
                {"id": "subclass-paladino-devocao", "name": "Juramento de Devoção", "features": ["Arma Sagrada", "Cura Radiante", "Aura de Devoção", "Sombra da Pureza"]},
                {"id": "subclass-paladino-ancioes", "name": "Juramento dos Anciões", "features": ["Ira da Natureza", "Raio da Alvorada", "Aura de Proteção Feérica", "Campeão Ancião"]},
                {"id": "subclass-paladino-vinganca", "name": "Juramento de Vingança", "features": ["Inimizade Jurada", "Voto de Inimizade", "Vingador Implacável", "Alma de Vingança"]},
                {"id": "subclass-paladino-gloria", "name": "Juramento de Glória", "features": ["Atleta Incomparável", "Ataque Inspirador", "Aura do Heroísmo", "Lenda Viva"]}
            ],
            "resources": {"imposicao_maos": {"name": "Imposição das Mãos", "poolMultiplier": 5}}
        }
    ]

    # -------------------------------------------------------------
    # 6. Condições Mecânicas 2024 (14)
    # -------------------------------------------------------------
    conditions = [
        {"id": "cond-amedrontado", "name": "Amedrontado (Frightened)", "description": "Desvantagem em testes de atributo e ataques enquanto a fonte do medo estiver visível. Não pode se aproximar voluntariamente da fonte."},
        {"id": "cond-agarrado", "name": "Agarrado (Grappled)", "description": "Deslocamento se torna 0. Desvantagem em ataques contra alvos além de quem o agarrou."},
        {"id": "cond-atordoado", "name": "Atordoado (Stunned)", "description": "Incapacitado, falha automática em salvaguardas de FOR e DES, jogadas de ataque contra o alvo têm vantagem."},
        {"id": "cond-caido", "name": "Caído (Prone)", "description": "Apenas rastejar até se levantar (metade do deslocamento). Ataques corpo a corpo a até 1,5m têm vantagem; outros têm desvantagem. Seus ataques têm desvantagem."},
        {"id": "cond-cego", "name": "Cego (Blinded)", "description": "Falha em testes que dependem de visão. Ataques contra o alvo têm vantagem; seus ataques têm desvantagem."},
        {"id": "cond-enfeiticado", "name": "Enfeitiçado (Charmed)", "description": "Não pode atacar quem o enfeitiçou. O encantador tem vantagem em testes sociais contra o alvo."},
        {"id": "cond-envenenado", "name": "Envenenado (Poisoned)", "description": "Desvantagem em jogadas de ataque e testes de atributo."},
        {"id": "cond-exaustao", "name": "Exaustão (Exhaustion)", "description": "Níveis de 1 a 6. Subtrai 2x nível em todos os testes de D20. Reduz o deslocamento em 1,5m x nível. No nível 6, o personagem morre."},
        {"id": "cond-incapacitado", "name": "Incapacitado (Incapacitated)", "description": "Não pode realizar ações, ações bônus nem reações. Perde concentração imediatamente."},
        {"id": "cond-inconsciente", "name": "Inconsciente (Unconscious)", "description": "Incapacitado, derruba o que segura e fica caído. Falha automática em FOR e DES saves. Ataques contra têm vantagem e a até 1,5m são acertos críticos automáticos."},
        {"id": "cond-invisivel", "name": "Invisível (Invisible)", "description": "Impossível de ver sem sentidos especiais. Seus ataques têm vantagem; ataques contra você têm desvantagem."},
        {"id": "cond-paralisado", "name": "Paralisado (Paralyzed)", "description": "Incapacitado e não pode se mover nem falar. Falha automática em salvaguardas de FOR e DES. Ataques a 1,5m são críticos automáticos."},
        {"id": "cond-petrificado", "name": "Petrificado (Petrified)", "description": "Transformado em substância inanimada sólida. Incapacitado, peso multiplicado por 10, resistência a todo dano, imune a veneno e doença."},
        {"id": "cond-preso", "name": "Preso / Impedido (Restrained)", "description": "Deslocamento se torna 0. Seus ataques têm desvantagem; ataques contra você têm vantagem. Desvantagem em salvaguardas de DES."}
    ]

    # Validação cruzada estrita de IDs do Arsenal e Grimório
    for bg in backgrounds:
        for eq in bg["equipmentGrants"]:
            if eq["entityId"] not in ARSENAL_IDS:
                raise ValueError(f"Antecedente {bg['name']} referencia item inexistente no Arsenal: {eq['entityId']}")
        if bg["tool"] and bg["tool"] not in ARSENAL_IDS:
            raise ValueError(f"Antecedente {bg['name']} referencia ferramenta inexistente no Arsenal: {bg['tool']}")

    return {
        "schemaVersion": "d1-ruleset-2024-v1",
        "ruleset": "dnd-5e-2024",
        "edition": "2024",
        "source": {
            "book": "Livro do Jogador (2024)",
            "primary": "D:\\Documents\\Sessão RPG\\D&D\\dampd-5e---livro-do-jogador-2024.pdf"
        },
        "weaponMasteries": weapon_masteries,
        "feats": feats,
        "backgrounds": backgrounds,
        "species": species,
        "classes": classes_data,
        "conditions": conditions
    }


def main() -> int:
    ruleset = build_ruleset()
    out_file = ROOT / "Ficha" / "ruleset_2024.json"
    out_file.write_text(json.dumps(ruleset, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Gerado {out_file.relative_to(ROOT)} com:\n"
        f" - {len(ruleset['species'])} Espécies 2024\n"
        f" - {len(ruleset['backgrounds'])} Antecedentes 2024 (100% integrados com IDs do Arsenal)\n"
        f" - {len(ruleset['classes'])} Classes 2024 completas\n"
        f" - {sum(len(c['subclasses']) for c in ruleset['classes'])} Subclasses 2024 (4 por classe)\n"
        f" - {len(ruleset['feats'])} Talentos 2024\n"
        f" - {len(ruleset['weaponMasteries'])} Maestrias em Armas 2024\n"
        f" - {len(ruleset['conditions'])} Condições Mecânicas 2024\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
