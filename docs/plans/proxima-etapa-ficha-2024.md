# Próxima etapa — Estrutura de dados robusta e ficha digital 2024

**Status:** planejamento registrado; implementação não iniciada por esta tarefa.
**Registro:** 06/09/2026.
**Orientação do usuário:** guardar o planejamento como próxima etapa do projeto, sem implementar.

## Objetivo e decisões de escopo

Manter o HTML final autocontido, mas construir uma camada de dados validada e um motor de ficha separado da renderização.

Decisões definidas com o usuário:

- Base de regras: D&D 5e de 2024, substituindo o perfil híbrido para novas fichas.
- Marco de conclusão: criação, uso em sessão e evolução de classe única do nível 1 ao 20.
- Automação: efeitos mecânicos completos, incluindo aplicação, expiração e interações.
- Conteúdo validado nesta etapa: Livro do Jogador 2024. Outros livros permanecem para consulta e fichas legadas, sem mistura automática.
- Alvos externos: informados pelo usuário; efeitos no próprio personagem são automatizados. Não incluir gerenciamento compartilhado de encontros.
- Rolagens: permitir dados físicos ou digitais, com a mesma resolução de regras.
- Fora deste marco: multiclasse, automação de suplementos e gerenciamento compartilhado de encontros.

## Diagnóstico da revisão

Observações referentes ao workspace em 06/09/2026, incluindo alterações locais preexistentes:

- **Referências ambíguas:** as 361 magias não possuem IDs; a ficha procura entidades por nome normalizado. Existem dois itens chamados “Poção de Cura” no Arsenal.
- **Regras interpretadas na interface:** equipamento inicial depende de divisão de frases e correspondência aproximada; CA depende de nomes, categorias e extração de números de texto.
- **Dados duplicados:** `RacasClasses` mantém os mesmos registros em `racas`/`classes` e novamente em `items`. A ficha também persiste resultados derivados.
- **Migração frágil:** a importação força `v1` e redefine o nível anteriormente aplicado; falhas de leitura do armazenamento são tratadas como coleção vazia.
- **Base híbrida:** o arquivo de criação declara compatibilidade 2024, mas progressões também estão codificadas no JavaScript. O PDF textual de 2024 encontrado localmente ainda não integra o pipeline.
- **Verificação insuficiente:** os 46 testes da ficha passaram na revisão, mas verificam principalmente presença de trechos de código.

## 1. Catálogos com identidade e contratos explícitos

- Introduzir um contrato comum: `id` imutável, `kind`, nome de exibição, aliases, edição, fontes, revisão do conteúdo, descrição estruturada e mecânicas específicas de cada tipo.
- Preservar IDs existentes quando válidos; atribuir IDs persistentes às magias, subclasses, habilidades, talentos e demais opções. Não regenerar IDs quando nomes ou páginas forem corrigidos.
- Substituir vínculos por nome por referências `{entityId}`. Manter `canonicalName` para busca e migração; atualizar o AGENTS.md na implementação para registrar essa evolução.
- Centralizar resolução e busca em um catálogo indexado. Cards de consulta, seletores e ficha devem hidratar a mesma entidade, com apresentações próprias.
- Manter uma única representação editável de cada registro. Listas agregadas como `items` serão geradas, eliminando cópias independentes.
- Separar texto do livro de campos calculáveis: peso com unidade, preço com moeda, fórmula de CA, dano, propriedades, requisitos e recursos. Campo desconhecido permanece desconhecido, sem regra presumida.
- Modelar equipamento inicial como concessões e grupos de escolha com quantidades, referências ou filtros estruturados. Remover interpretação de frases e seleção automática do primeiro resultado.
- Fazer o build bloquear IDs duplicados, referências quebradas, tipos inválidos e escolhas impossíveis. Emitir relatório de cobertura mecânica por entidade.

## 2. Conteúdo 2024 e organização do código

- Cadastrar a fonte local `D:\Documents\Sessão RPG\D&D\dampd-5e---livro-do-jogador-2024.pdf`, identificando edição, tradução, páginas e procedência. Na revisão, o arquivo abriu com PyMuPDF e apresentou texto extraível; a conferência integral do conteúdo permanece para a implementação.
- Extrair e revisar espécies, antecedentes, classes, subclasses, talentos, equipamentos, magias e regras necessárias à ficha. Preservar a cadeia bruto → revisado → final, com revisão semântica por subagente e conferência na fonte.
- Manter conteúdo antigo identificado pela edição e disponível para consulta e fichas legadas. Novas fichas 2024 selecionarão somente conteúdo validado para esse perfil.
- Centralizar progressões de níveis, concessões e limites em dados versionados, removendo tabelas concorrentes do JavaScript.
- Separar fontes de desenvolvimento em catálogo, regras, persistência e interface, usando JavaScript puro. O build continuará produzindo um único `index.html`.
- Incorporar CSS compilado e recursos visuais necessários ao HTML para eliminar a dependência atual de CDN no funcionamento offline.

## 3. Ficha versionada e motor de efeitos

O novo contrato `CharacterV2` separará:

| Parte | Conteúdo |
|---|---|
| Identificação | ID, versão do schema e perfil/revisão das regras |
| Construção | Espécie, antecedente, classe, escolhas e histórico por nível |
| Posses e magias | Referências aos catálogos e estado de cada aquisição |
| Sessão | PV, recursos gastos, condições, concentração e efeitos ativos |
| Ajustes | Alterações explícitas do Mestre, com justificativa |
| Metadados | Revisão de salvamento e informações de migração |

- Itens terão identidade de instância além do ID do catálogo, permitindo duas cópias com cargas, sintonização e estados diferentes.
- Concessões registrarão sua origem: classe, espécie, talento ou escolha. Trocar uma origem removerá apenas o que ela concedeu.
- Estatísticas derivadas serão calculadas por funções puras, sem alterar ficha durante renderização ou exportação. A interface mostrará a composição de bônus e penalidades.
- Ações como dano, cura, conjuração, descanso e evolução passarão por uma única operação: validar, calcular consequências, apresentar escolhas necessárias e salvar.
- Efeitos usarão operações estruturadas: modificadores, vantagem/desvantagem, condições, resistência/imunidade, dano/cura, concessões e consumo/recuperação de recursos. Sem executar código vindo de JSON.
- Cada efeito registrará origem, alvo, duração, gatilhos e critérios de encerramento. A resolução tratará concentração, sobreposição e exceções conforme a fonte.
- Dados físicos e digitais alimentarão a mesma resolução; registrar dados brutos, modificadores e resultado.
- Turnos, tempo decorrido, circunstâncias e resultados de alvos externos serão informados pelo usuário. Efeitos mecânicos no personagem serão aplicados automaticamente; decisões narrativas continuarão com o Mestre.

## 4. Funcionalidades e migração

- Finalizar criação com escolhas obrigatórias, pré-requisitos e cards de talentos/habilidades completos.
- Implementar dano, cura, PV temporários, testes de morte, dados de vida, condições, exaustão e concentração.
- Implementar espaços de magia, preparação, grimório, conjuração por diferentes origens e recursos específicos de classe.
- Implementar descansos com prévia das recuperações e aplicação conforme o perfil 2024.
- Substituir edição isolada de nível por assistente: apresentar concessões, colher escolhas e PV, validar e aplicar uma única vez. Permitir cancelar antes da aplicação e desfazer a última operação.
- Manter localStorage nesta etapa, com armazenamento V2 separado, cópia de segurança anterior à migração e detecção de conflito entre abas.
- Migrar V1 → V2 sem converter automaticamente personagens híbridos em personagens 2024. Preservar conteúdo sem correspondência como pendência recuperável; ambiguidades exigirão escolha de card.
- Não substituir dados corrompidos por coleção vazia. Oferecer recuperação/exportação e impedir sobrescrita silenciosa.
- Validar importações por versão e estrutura. Versões futuras incompatíveis não serão reinterpretadas como V1.

## 5. Ordem de entrega e critérios de conclusão

**Sequência:** contratos e auditoria → catálogo e fontes 2024 → persistência/migração → cálculos e efeitos → interface de sessão → evolução → validação final.

A implementação deverá demonstrar:

- Renomear uma entidade não quebra fichas; homônimos são resolvidos por ID.
- Equipamento inicial sempre aponta para cards reais e preserva quantidades e escolhas.
- Recalcular ou exportar não altera PV, escolhas nem histórico de nível.
- Migração repetida não duplica fichas, itens ou concessões; armazenamento inválido e quota excedida não apagam dados.
- Testes executáveis cobrem cálculos, efeitos simultâneos, concentração, recuperação, recursos insuficientes e evolução sem aplicação duplicada.
- Uma matriz cobre todas as classes e subclasses do Livro 2024, suas progressões e efeitos mecânicos. Lacunas permanecem visíveis e impedem declarar essa cobertura concluída.
- Fluxos completos funcionam em navegador desktop e celular, sem rede: criar, equipar, conjurar, sofrer efeitos, descansar, evoluir, fechar, reabrir e importar/exportar.

As alterações locais existentes devem ser preservadas. Este documento registra trabalho futuro e não autoriza sua execução imediata, commit ou publicação.
