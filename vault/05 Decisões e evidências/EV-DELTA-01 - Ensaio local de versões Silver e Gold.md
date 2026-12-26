---
id: "EV-DELTA-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou um teste local de escrita e leitura por versão com valores fictícios."
apoio_ia: "ChatGPT"
resumo: "O leitor recuperou as versões 0, 1 e 0 de um histórico e uma fato de teste. A execução no MinIO segue pendente."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Matriz de reconciliação]]"
  - "Saída local de piloto_delta.py em 26/12/2026, SHA-256 f73474d4fd315ad6e85d348a17e19e2ffa284b27eb5d780aab470ed61d799cad."
---

# EV-DELTA-01 - Ensaio local de versões Silver e Gold

## Execução

Em 26/12/2026, o assistente executou um ensaio em diretório temporário local com deltalake 1.6.6, PyArrow 25.0.1 e DuckDB 2.0.0 em outro processo. O piloto registrou `PILOTO_DELTA_OK`. Os dados são sintéticos. O teste não acessou o servidor, o MinIO, a DAG nem os modelos dbt da equipe.

## Recorte e método

Criar duas versões do histórico e da fato, mantendo as dimensões de órgão, fornecedor e tempo em v0. O primeiro instrumento passa de R$ 100,10 para R$ 110,11 em 02/01/2026. O segundo permanece com R$ 25,50 e órgão desconhecido. Construir explicitamente os intervalos do histórico e consultar 0, 1 e 0 via `delta_scan`. Comparar linhas e valores com as versões abertas, inclusive depois das junções. Verificar DECIMAL(18,2) e códigos com zeros iniciais.

| Leitura | Histórico | Abertas | Fato | Sem órgão | Esperado (R$) | Observado (R$) | Diferença (R$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v0 | 2 | 2 | 2 | 1 | 125,60 | 125,60 | 0,00 |
| v1 | 3 | 2 | 2 | 1 | 135,61 | 135,61 | 0,00 |
| v0 novamente | 2 | 2 | 2 | 1 | 125,60 | 125,60 | 0,00 |

A checagem rejeitou um total esperado incorreto e a criação inicial de tabelas no mesmo destino ocupado.

## Conclusão

A leitura versionada local preservou a precisão da correção e o acesso ao corte anterior. A reconsulta de v0 não alterou a versão ativa. O ensaio não comprova idempotência do pipeline, execução de snapshots dbt ou ativação atômica da Gold.

Revisão humana pendente. Repetir no scheduler com a opção explícita `--minio`, que cria e conserva um subdiretório exclusivo para dados sintéticos em `lake-dev/_validacao/airflow-minio/`. Conferir as versões instaladas e o resultado antes de planejar a escrita nos destinos definitivos.
