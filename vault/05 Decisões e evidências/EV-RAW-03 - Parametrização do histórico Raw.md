---
id: "EV-RAW-03"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Vinculou o PR #24 e as verificações de CI à evidência do SCRUM-118."
apoio_ia: "ChatGPT"
resumo: "Sondagem da paginação sem datas e validação da ingestão parametrizada das duas fontes."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/ingestao"
  - "area/engenharia"
historias:
  - "[[US-07 - Extração para Raw]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Q-01 - Escopo e acesso às fontes]]"
  - "[[product_backlog_building]]"
  - "[SCRUM-118](https://mirlenyalves95.atlassian.net/browse/SCRUM-118)"
  - "[PR #24 e verificações de CI](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/24/checks)"
  - "[Especificação da API](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/v1/swagger.yaml)"
  - "DE - Jaime, orientação de execução da Sprint 2 em 20/12/2026"
---

# EV-RAW-03 - Parametrização do histórico Raw

## Execução

Em 20/12/2026, Jaime confirmou a parametrização de todo o acervo acessível da API e do CSV aprovado. A implementação do SCRUM-118 usa `ingestion/raw_pilot.py`, na branch `feat/eng-parametriza-raw`, a partir de `612fbcc`. O destino segue restrito ao `lake-dev`.

A sondagem fez duas consultas públicas de leitura com `page=1` e `page=2`, sem datas. Apenas contagens foram retidas. O OpenAPI expõe `page`, `data_assinatura_inicio` e `data_assinatura_fim`. A lista usa `sumary` para informar numeração e totais.

## Recorte e método

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | --- | --- | --- | --- |
| Páginas 1 e 2 sem datas | Numeração explícita e igualdade dos totais das duas respostas | Páginas 1 e 2, ambas com 100 linhas, 6.370 páginas e 636.943 registros declarados | 0 IDs repetidos entre as páginas | Mostra o contrato HTTP nas páginas lidas. O total é uma observação da fonte |
| Histórico acima do limite anterior | Ingerir 53 páginas sintéticas com limite explícito | 53 páginas e 53 linhas. A linha sintética sem assinatura foi preservada | 0 linhas | A seleção integral não envia filtro de assinatura |
| Janela parametrizada | Enviar limites inclusivos, inclusive 29/02 em ano bissexto | As datas enviadas coincidiram com as bordas esperadas e as duas linhas foram preservadas | 0 | A CLI recebe ISO e a requisição usa DD/MM/AAAA |
| CSV selecionado | Ler o nome aprovado e exigir o SHA-256 correspondente | O teste aceitou o conteúdo sintético esperado e recusou o hash diferente | 0 | As colunas continuam em texto, com teste de zero inicial |
| Janela vazia e contagem divergente | Publicar zero linhas quando confirmado pela API e recusar a captura com contagem divergente | Janela vazia publicou a lista de arquivos vazia. Contagem divergente não publicou manifesto | 0 | Somente lotes completos podem seguir para a Bronze |

Os 13 testes passaram com Python 3.11.18 e 3.14.4 pelo comando `python -m unittest discover -s tests -v`. A conferência de estilo com `ruff check ingestion/ tests/test_raw_pilot.py` e o validador do vault também passaram. Os comandos de operação estão em `docs/piloto-ingestao-raw.md`.

## Conclusão

A CLI suporta ler todo o acervo da API com limite explícito e filtrar janelas por assinatura. O histórico mantém o conteúdo original das linhas, inclusive assinaturas ausentes, e usa SQLite temporário para detectar IDs repetidos sem acumular o conjunto em memória. O manifesto registra os totais informados, o modo de consulta e as datas de assinatura observadas. O CSV é lido por inteiro de um objeto aprovado com hash explícito ou pelos parâmetros do piloto.

O SCRUM-119 precisa comprovar a cobertura e as contagens no MinIO, incluindo o universo sem assinatura válida e as mudanças ocorridas durante a captura. A sondagem cobre duas páginas. A fonte pode mudar em uma varredura longa. A listagem de outras versões do CSV, a capacidade no servidor e a publicação da Gold continuam pendentes de ensaio. O Jira foi consultado apenas para leitura.
