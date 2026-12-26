---
id: "EV-BR-05"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou a auditoria dos pares de chaves nas versões Delta v0 e v1 e o alcance da reobservação."
apoio_ia: "ChatGPT"
resumo: "Cada corte e a união contêm 636.943 pares únicos de id e isn_sic. Os 218 IDs reobservados mantiveram o vínculo."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-05 - Grão e modelo dimensional]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Saída agregada de validar_id_isn.py fornecida por Jaime em 26/12/2026."
  - "[[EV-AIRFLOW-05 - Janela real Raw e Bronze no Airflow]]"
  - "[[EV-AIRFLOW-06 - dbt no Airflow e leitura versionada da Bronze]]"
  - "[[EV-BR-03 - MERGE e proteção contra lotes antigos]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[Q-02 - Grão, chaves e versão da fato]]"
---

# EV-BR-05 - Validação histórica de id e isn_sic

## Execução

Jaime executou `validar_id_isn.py` no serviço `airflow-scheduler` com DuckDB 2.0.1, em 26/12/2026 às 13:32:24 UTC (10:32:24 em Fortaleza). O resultado agregado foi `OK_NOS_CORTES_V0_V1`. A conferência leu as versões Delta 0 e 1 de `s3://lake-dev/bronze/contratos` sem disparar a DAG.

## Recorte e método

Cada corte inclui toda a Bronze de contratos, antes dos filtros de elegibilidade da Gold. A consulta compara o `id` da Bronze com o do JSON e extrai `isn_sic` como texto, aparando espaços e tratando vazios como nulos. A unidade da contagem é uma linha por ID de origem em cada corte.

| Métrica | Esperado por corte | v0 | v1 |
| --- | ---: | ---: | ---: |
| Linhas | 636.943 | 636.943 | 636.943 |
| IDs distintos | 636.943 | 636.943 | 636.943 |
| ISNs distintos | 636.943 | 636.943 | 636.943 |
| Pares distintos preenchidos | 636.943 | 636.943 | 636.943 |
| IDs nulos | 0 | 0 | 0 |
| ISNs ausentes ou vazios | 0 | 0 | 0 |
| ISNs fora do formato inteiro | 0 | 0 | 0 |
| JSON inválido | 0 | 0 | 0 |
| IDs divergentes do JSON | 0 | 0 | 0 |
| IDs com vários ISNs | 0 | 0 | 0 |
| ISNs com vários IDs | 0 | 0 | 0 |
| Repetições exatas de par | 0 | 0 | 0 |

Na união dos cortes, a contagem permaneceu em 636.943 pares distintos, sem conflitos em qualquer direção. Dos 636.943 IDs comparáveis, nenhum mudou de ISN e 218 mudaram de lote. Os outros 636.725 permaneceram no mesmo lote. A EV-AIRFLOW-05 documenta que a janela de 03/06/2024 atualizou a observação e a linhagem dos 218 registros, preservando o conteúdo.

### Consulta de conferência dos vínculos

A consulta abaixo reproduz a comparação entre versões após verificar unicidade e completude em cada corte.

```sql
WITH cortes AS (
    SELECT 0 AS versao, id, _batch_id AS lote, payload_json
    FROM delta_scan('s3://lake-dev/bronze/contratos', version => 0)
    UNION ALL
    SELECT 1 AS versao, id, _batch_id AS lote, payload_json
    FROM delta_scan('s3://lake-dev/bronze/contratos', version => 1)
), chaves AS (
    SELECT versao, id, lote,
           nullif(trim(json_extract_string(payload_json, '$.isn_sic')), '') AS isn
    FROM cortes
)
SELECT count(*) AS ids_comparaveis,
       count(*) FILTER (WHERE a.isn IS DISTINCT FROM b.isn) AS trocas_de_isn,
       count(*) FILTER (WHERE a.lote <> b.lote) AS reobservados
FROM chaves AS a
JOIN chaves AS b USING (id)
WHERE a.versao = 0 AND b.versao = 1;
```

## Conclusão

A relação 1:1 observada sustenta manter o MERGE da Bronze por `id` e usar `isn_sic` como chave de negócio candidata da Silver. A proposta da Gold considera uma versão por ISN elegível no corte. A contagem de contratos elegíveis ainda depende das regras de tipo e versão.

O teste cobre duas versões e 218 reobservações sem mudança de conteúdo. A Q-02 permanece aberta para verificar uma alteração de negócio, a geração de histórico SCD2 e a conciliação da fato. Recomenda-se testar conflitos nos dois sentidos a cada lote antes do snapshot. Revisão humana pendente. [[Matriz de reconciliação]]
