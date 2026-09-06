# Avaliacao NuExtract3 no Projeto D1

Data: 2026-05-31

## Objetivo

Comparar NuExtract3 local via LM Studio contra a pipeline atual do D1, priorizando qualidade dos dados e fidelidade ao schema JSON usado pelo app.

Servidor testado:

```powershell
lms server status
lms load nuextract3
python tools\nuextract_d1_compare.py --case all --api http://localhost:9000/v1 --model nuextract3
```

## Casos Testados

| Caso | Fonte | Entrada | Resultado |
|---|---|---|---|
| Grimorio `spells-page-275` | Livro do Jogador, `page_pdf=275` | imagem + texto PyMuPDF | Revisao direcionada para vazamento `: 1 minuto` em `RECUO ACELERADO`. |
| Grimorio `spells-page-287` | Livro do Jogador, `page_pdf=287` | imagem + texto PyMuPDF | Bom para detectar/remover vazamento `: 1 ação`; incompleto em magias que continuam para outra coluna/pagina; `classes` ausente porque nao esta na pagina. |
| Arsenal `arsenal-page-204` | Guia do Mestre, `page_pdf=204` | imagem-only | Bom para itens e tabela da `Pocao de Resistencia`; tabela bateu com JSON atual. Ainda erra schema (`categoria=Poção` em vez de `Item mágico`, `tipo=null`) e teve OCR de nome (`OLHOS DE ÁGUA`). |
| Bestiario `monster-page-13` | Manual dos Monstros, `page_pdf=13` | imagem + texto PyMuPDF | Bom para stat block mecanico: CA, atributos e acoes completas. Ruim para completude de lore e perdeu idioma `Aarakocra`. |
| RacasClasses `racas-page-39` | Livro do Jogador, `page_pdf=39` | imagem + texto PyMuPDF | Rejeitado para aplicacao: o modelo perdeu habilidades raciais e interpretou parte da pagina como sub-raca. |

## Conclusao

NuExtract3 nao deve substituir a extracao deterministica atual de ponta a ponta. Ele deve entrar como etapa de revisao/candidato estruturado para paginas problemáticas, tabelas e stat blocks.

A camada implementada em `tools/nuextract_d1_compare.py` agora grava `review_candidates` no summary de cada caso. Esses candidatos sao agressivos na deteccao, mas conservadores na escrita: o script so marca `accepted_candidate` quando a proposta preserva schema, categoria/tipo, paginacao e campos existentes relevantes.

Quando o usuario autorizar aplicacao, use `--apply-summary` com alvos explicitos. O aplicador altera apenas candidatos aceitos; candidatos rejeitados ou `no_candidate` nao sao escritos.

Uso recomendado por modulo:

- Grimorio: usar para auditar vazamentos de cabecalho/campo dentro de `description`, mas bloquear substituicao se `length_ratio < 0.95` ou se `classes` vier vazio sem merge da lista de classes existente.
- Arsenal: usar imagem-only para tabelas e itens magicos; depois normalizar `categoria/tipo` pelo schema do D1 e reconciliar nomes contra o indice atual.
- Bestiario: usar imagem + texto para stat blocks e acoes; nao usar para substituir `descricao` sem checagem de completude por tamanho/secoes.
- RacasClasses: ainda precisa de caso dedicado; deve ser o proximo alvo porque o modulo e mais semantico e menos puramente tabular.

## Guarda-corpos da Camada de Revisao

- Aplicar alteracoes somente com `--apply-summary` e `--target` explicitos.
- Reconciliar nomes contra o indice atual do modulo antes de aceitar candidato.
- Preservar `id`, `categoria`, `tipo`, `fonte`, `pagina_livro`, `pagina_pdf` e `referencia` nos itens do Arsenal.
- Em magias, propor apenas `description` e preservar listas de classe existentes.
- Rejeitar substituicao de texto quando a descricao extraida vier muito mais curta que a atual.
- Rejeitar monstro quando perder idioma, acoes ou lore ja existente.
- Usar imagem-only para Arsenal quando o objetivo for tabela; texto PyMuPDF pode achatar tabelas.
- Usar imagem + texto PyMuPDF para Bestiario quando o objetivo for stat block e acoes.

## Arquivos Gerados

- `spells-page-287.nuextract.json`
- `spells-page-287.summary.json`
- `spells-page-275.nuextract.json`
- `spells-page-275.summary.json`
- `arsenal-page-204.nuextract.json`
- `arsenal-page-204.summary.json`
- `monster-page-13.nuextract.json`
- `monster-page-13.summary.json`
- `racas-page-39.nuextract.json`
- `racas-page-39.summary.json`

O script reproduzivel fica em `tools/nuextract_d1_compare.py`.
