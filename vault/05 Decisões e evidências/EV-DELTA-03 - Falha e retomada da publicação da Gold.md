---
id: "EV-DELTA-03"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou a falha simulada entre dimensão e fato e a retomada no disco e no MinIO."
apoio_ia: "ChatGPT"
resumo: "O leitor manteve R$ 125,60 durante a falha simulada. A retomada publicou R$ 135,61 e a repetição preservou as versões no disco e no MinIO."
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
  - "Duas saídas agregadas de piloto_publicacao.py fornecidas por Jaime em 26/12/2026."
  - "[[EV-DELTA-02 - Escrita e leitura no scheduler e MinIO]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
---

# EV-DELTA-03 - Falha e retomada da publicação da Gold

## Execução

Em 26/12/2026, Jaime executou `piloto_publicacao.py` no serviço `airflow-scheduler`, primeiro em disco temporário e depois com `--minio`. Ambas as execuções retornaram `PUBLICACAO_OK`. Versões informadas nas duas saídas agregadas fornecidas por Jaime — deltalake 1.6.6, PyArrow 26.0.1 e DuckDB 2.0.1. O segundo ensaio usou `s3://lake-dev/_validacao/airflow-minio/publicacao-4043ee522937417ab0c48c78238fb5af/`.

O SHA-256 da cópia de referência do script é `366a42d25eba4604df4fc66b2aec61c70efed908eb2a3d6767390b9a63903502`. A saída do servidor não contém hash, commit nem horário. O script é avulso.

## Recorte e método

Dois instrumentos fictícios, uma linha por ISN, com um órgão desconhecido (chave −1). O leitor resolve `ativa.json` e fixa as quatro versões do manifesto para a consulta. O ensaio usa um escritor e confere as linhas e os valores exatos após a junção com as três dimensões. Os manifestos de teste guardam apenas o mapa de versões.

| Tabela Delta | P0 ativa | Após interrupção, em disco ou no MinIO | P1 ativa |
| --- | ---: | ---: | ---: |
| dim_orgaos | 0 | 1 | 1 |
| dim_fornecedores | 0 | 0 | 0 |
| dim_tempo | 0 | 0 | 0 |
| fct_contratos | 0 | 0 | 1 |

O script interrompeu a carga logo depois de gravar a nova dimensão de órgãos. A validação rejeitou a combinação parcial antes de trocar a referência. A retomada aproveitou a dimensão já gravada e atualizou a fato. A diferença de R$ 10,01 decorre da alteração de um único instrumento de R$ 100,10 para R$ 110,11. O outro manteve R$ 25,50.

| Controle | Esperado | Disco | MinIO | Diferença |
| --- | ---: | ---: | ---: | ---: |
| Publicação parcial bloqueada | Sim | Sim | Sim | Nenhuma |
| Total ativo após falha (R$) | 125,60 | 125,60 | 125,60 | 0,00 |
| Total ativo após retomada (R$) | 135,61 | 135,61 | 135,61 | 0,00 |
| Novas versões Delta ao repetir o lote no mesmo ensaio | 0 | 0 | 0 | 0 |
| Releitura de P0 após P1 | Preservada | Preservada | Preservada | Nenhuma |
| Linhas na fato | 2 | 2 | 2 | 0 |
| Linhas sem órgão | 1 | 1 | 1 | 0 |

## Conclusão

O ensaio atende ao cenário sintético de interrupção entre dimensão e fato previsto na DEC-DELTA-01. A consistência depende de o leitor respeitar o manifesto. Consultar a versão mais recente de cada tabela separadamente exporia o estado intermediário. A releitura de P0 não trocou a publicação ativa.

A interrupção foi uma exceção controlada no mesmo processo. Cada invocação cria uma área nova. Permanecem em aberto a recuperação depois de encerrar o processo, a concorrência entre escritores, o manifesto com linhagem completa, a atualização real do Power BI e a conciliação da população de negócio conforme a [[Matriz de reconciliação]]. Revisão humana pendente.

Próxima prova de engenharia para a US-11 — executar um snapshot dbt em DuckDB, interromper antes de gravar o histórico Delta, reabrir o estado persistido e repetir o lote. Conferir identidade das versões, intervalos contíguos, uma versão aberta por ISN e ausência de duplicação.
