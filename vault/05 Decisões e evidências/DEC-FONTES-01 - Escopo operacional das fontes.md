---
id: "DEC-FONTES-01"
tipo: "decisao"
estado: "proposto"
criado_em: "2026-12-11"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-11"
ultimo_resumo: "Propôs período, revarredura e controle de substituição do CSV a partir dos perfis das fontes."
apoio_ia: "ChatGPT"
resumo: "Recorte operacional inicial da API de contratos e do objeto CSV de unidades gestoras."
tags:
  - "projeto/conecta-bi"
  - "tema/decisao"
  - "area/engenharia"
questao: "[[Q-01 - Escopo e acesso às fontes]]"
substitui: ""
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[DEC-US07-RAW-01 - Proposta de ingestão para Raw]]"
evidencias:
  - "[[EV-RAW-01 - Execução do piloto de ingestão Raw]]"
---

# DEC-FONTES-01 - Escopo operacional das fontes

## Questão e contexto

A [[US-04 - Exploração da API e do S3]] requer um recorte de trabalho reproduzível. O perfil da API cobre amostras de junho/2024, junho/2025 e novembro/2026, e o piloto da Raw cobre novembro/2026. O perfil do S3 confirma somente um objeto CSV público, com anos 2022–2026. Não há evidência da frequência oficial de publicação ou da política de troca do objeto. O detalhamento técnico, incluindo filtros, paginação, erros, esquema e SHA, está em [docs/escopo_fontes.md](../../docs/escopo_fontes.md).

## Opções e impacto

| Alternativa | Efeito sobre dados, operação ou BI | Evidência para comparar |
| --- | --- | --- |
| Carregar toda a história sem limites | Pode exceder recursos, obscurecer lacunas e alegar cobertura não medida | A amostra de jun/2024 alcançou 53 páginas; o piloto limita 40 |
| Usar somente novembro/2026 | É executável agora, mas não sustenta análise histórica | [[EV-RAW-01 - Execução do piloto de ingestão Raw]] |
| Iniciar em 2024 e avançar por meses completos | Permite aferir cobertura, duração e lacunas sem presumir sucesso da carga integral | [[EV-API-01]]; [[EV-RAW-01 - Execução do piloto de ingestão Raw]] |

## Decisão e validação

**Proposta interna, sujeita à revisão da equipe:**

1. Backfill inicial dos contratos por data de assinatura, de **01/01/2024 a 30/11/2026**, em 35 janelas mensais completas. Iniciar pelo mês de novembro/2026 já testado; validar capacidade e completar as demais janelas com manifesto por lote. A execução integral e a disponibilidade de todos os meses ainda não foram comprovadas.
2. Depois de implementado, revarrer diariamente o mês corrente e os dois meses anteriores; revarrer trimestralmente todo o histórico desse recorte. A variação de 2.713 para 2.721 contratos em novembro/2026 justifica rechecagem, sem indicar periodicidade oficial da API. Manter lotes imutáveis para comparar versões.
3. Para o cadastro, fixar o objeto `s3://mentoria-datasets/unidade_gestora_202612050722.csv` e SHA-256 `f93422a36ece9462672529695801796fbd89790b3383eba40a1171c4f21fd231`. Sondar metadados semanalmente; verificar o conteúdo por GET e hash antes de ingerir. Mudança de objeto, cabeçalho ou hash interrompe a promoção e exige análise da equipe e novo lote. Nenhuma substituição automática nem descoberta por listagem de bucket.
4. Preservar todos os tipos de contrato na Raw. A inclusão de tipos nos indicadores, o grão definitivo, a versão elegível e o vínculo temporal com o cadastro permanecem em Q-02, Q-03 e Q-04. Contratos de 2022–2023 ficam fora do primeiro backfill; a presença desses anos no CSV não prova cobertura equivalente da API.

**Validação:** proposta preparada por DE - Jaime em 11/12/2026 com apoio de IA; aprovação humana do recorte ainda não registrada. Não atribuir aprovação a Renan ou Felipe. A equipe revisará internamente, sem contato com a mentoria. Q-01 continua aberta até registrar essa revisão. A política está documentada, mas o agendamento e a carga completa não estão implementados.

## Notas afetadas

[[Q-01 - Escopo e acesso às fontes]]; [[US-04 - Exploração da API e do S3]]; [[EV-API-01]]; [[EV-S3-01 - Perfil do cadastro de unidades gestoras]]; [[Registro de decisões e evidências]]. As decisões de modelagem permanecem nas questões específicas.

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-11 | DE - Jaime | ChatGPT | Criação da proposta de recorte operacional |
