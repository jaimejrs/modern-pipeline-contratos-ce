---
id: "EV-RAW-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-07"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-07"
ultimo_resumo: "Registrou contagens e manifestos dos dois lotes do piloto Raw executados no servidor."
apoio_ia: "ChatGPT"
resumo: "Execução do piloto US-07 no lake-dev: CSV de unidades e contratos de novembro de 2026 em Raw Parquet."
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
  - "[[DEC-US07-RAW-01 - Proposta de ingestão para Raw]]"
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "docs/piloto-ingestao-raw.md"
---

# EV-RAW-01 - Execução do piloto de ingestão Raw

## Execução

Em 07/12/2026, Jaime executou no servidor Ubuntu o piloto da [[US-07 - Extração para Raw]] com o código do commit `4eea1cf` (`main` após o PR #8), em `APP_ENV=dev`, bucket MinIO `lake-dev`. Informou que a instalação das dependências fixadas e `python -m unittest discover -s tests -v` terminaram sem erro. A fonte desta evidência são as saídas saneadas do CLI e das consultas aos manifestos enviadas por Jaime na conversa; nenhum registro de contrato, CNPJ ou credencial foi copiado para o vault.

Os comandos de carga foram `APP_ENV=dev CODE_VERSION="$(git rev-parse --short HEAD)" .venv/bin/python -m ingestion.raw_pilot unidades` e o correspondente para `contratos`, conforme `docs/piloto-ingestao-raw.md`. Cada lote cria Parquet com `payload_json` e publica `_manifest.json` somente após conferir os rodapés dos arquivos; o sucesso de ambos foi verificado por resumo do manifesto.

| Fonte | Lote | Prefixo no lake-dev | Recorte |
| --- | --- | --- | --- |
| CSV público de unidades gestoras | `e3c9de6589414a8786ef6512ea3978ce` | `raw/year=2026/month=12/day=07/source=unidades/batch=e3c9de6589414a8786ef6512ea3978ce/` | Objeto `unidade_gestora_202612050722.csv`, hash aprovado em [[EV-S3-01 - Perfil do cadastro de unidades gestoras]] |
| API de contratos | `d65ab4a1873e462ea68dfee283c896ad` | `raw/year=2026/month=12/day=07/source=contratos/batch=d65ab4a1873e462ea68dfee283c896ad/` | `data_assinatura_inicio=01/11/2026` a `data_assinatura_fim=30/11/2026` |

## Recorte e método

O CLI percorreu o CSV inteiro e a janela de assinatura da API página a página. Jaime leu `_manifest.json` de cada lote e somou `files[].rows`, sem listar payloads. A data `year=/month=/day=` do caminho representa a extração, não a assinatura do contrato. A API foi consultada em 07/12/2026; sua contagem pode mudar entre execuções.

| Métrica ou cenário | Esperado para o piloto | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| CSV: linhas extraídas vs. linhas nos Parquet | Iguais; referência de perfil: 5.023 | 5.023 vs. 5.023 | 0 | Manifesto `complete`, 1 Parquet; `pages=0` por ser CSV. |
| API: linhas extraídas vs. linhas nos Parquet | Iguais à resposta da execução | 2.721 vs. 2.721 | 0 | Manifesto `complete`, 28 páginas, 1 Parquet. |
| API: perfil anterior vs. execução atual | Referência anterior: 2.713, sem meta de imutabilidade | 2.721 | +8 | Variação observada em relação ao perfil documentado; requer comparação de versões se houver análise de alterações. |
| API: soma dos tamanhos dos arquivos do manifesto | Medição da execução | 1.690.176 bytes | — | Tamanho do único Parquet listado, não do CSV nem do bucket inteiro. |

O manifesto de contratos registra `started_at_utc=2026-12-07T15:30:18.993602+00:00` e `completed_at_utc=2026-12-07T15:31:02.217516+00:00`, intervalo de aproximadamente **43,2 segundos**. Não foi informado tempo do lote CSV, pico de RSS, tamanho do Parquet CSV ou teste de reexecução. Não inferir esses números a partir do tamanho da origem.

## Conclusão

**Observado:** as duas fontes foram escritas em lotes distintos de `lake-dev`; os manifestos estão completos e as contagens dos Parquet conferem com as extrações. O código da carga valida o SHA-256 esperado do CSV antes de publicar o lote; a execução bem-sucedida é compatível com o arquivo aprovado em EV-S3-01. O resultado comprova o piloto da janela de novembro de 2026 e do objeto CSV indicado.

**Em aberto:** o período oficial e a cadência de produção dependem de [[US-04 - Exploração da API e do S3]] e [[Q-01 - Escopo e acesso às fontes]]. O aceite principal da US-07 exige **carga completa do período acordado**; portanto, esta evidência não promove a história para `concluído`. Ainda faltam registrar pico de memória, teste de falha/reexecução e política de consumo de lotes incompletos. A diferença de oito contratos em relação ao perfil anterior não implica, sozinha, duplicidade ou erro da API. Revisão humana da evidência por Jaime e conciliação do escopo permanecem pendentes.
