---
id: "EV-BR-09"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou a primeira medição de leitura, tipagem e associação em escala no scheduler."
apoio_ia: "ChatGPT"
resumo: "A leitura e a associação em DuckDB levaram 3,579 s com pico de RSS de 1.067,21 MiB. Os 199.791 ISNs elegíveis e R$ 110.822.959.240,69 foram preservados."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Agregados da execução de capacidade_bronze.py fornecidos por Jaime em 26/12/2026."
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-BR-07 - Associação anual da Bronze e exceções]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-10]]"
---

# EV-BR-09 - Capacidade de leitura e associação da Bronze

## Execução

Jaime executou `capacidade_bronze.py` em 26/12/2026 no serviço `airflow-scheduler`, usando `/opt/airflow/dbt-venv/bin/python` e DuckDB 2.0.1. A saída agregada registra 20:22:22,938840 UTC (17:22:22 em Fortaleza) e `LEITURA_CONCILIADA`. Uma execução, duas threads, limite DuckDB de 1.536 MB e limite de temporários de 2 GB. O diretório temporário tinha 195.002 MiB livres no início.

SHA-256 da cópia de referência do script avulso — `5db8b455045e40003fb86625512db9c15ede39ade6e7853ed079ba0f1e27d5f0`. A saída não informa commit nem hash do arquivo executado.

## Recorte e método

Leitura de `s3://lake-dev/bronze/contratos` v1 e `s3://lake-dev/bronze/unidades` v0 por `delta_scan`. O script tipou os campos de controle em tabelas temporárias. Reproduziu a população provisória da EV-BR-06 e os vínculos por ano de assinatura da EV-BR-07. O cadastro contém 5.023 chaves anuais de UG, 670 chaves anuais de órgão, 101 UGs com zero inicial e nenhuma chave inválida. A lista de órgãos foi deduplicada por exercício antes da associação. O controle financeiro considera valor contratado.

| Métrica | Referência | Observado | Diferença |
| --- | ---: | ---: | ---: |
| Linhas, IDs distintos e ISNs distintos na origem, cada medida | 636.943 | 636.943 | 0 |
| ISNs elegíveis antes e depois da associação | 199.791 | 199.791 | 0 |
| Linhas depois da associação | 199.791 | 199.791 | 0 |
| Valor antes e depois da associação (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |
| Sem cobertura anual | 98.850 | 98.850 | 0 |
| Com órgão encontrado | 90.267 | 90.267 | 0 |
| Sem órgão em ano coberto | 10.674 | 10.674 | 0 |
| Valor sem órgão em ano coberto (R$) | 3.773.762.212,99 | 3.773.762.212,99 | 0,00 |
| Conflitos com ambos os vínculos encontrados | 35 | 35 | 0 |

As três classes de cobertura somam 199.791. Os 35 conflitos pertencem ao grupo com órgão encontrado. Dos 10.674 sem órgão em ano coberto, 6.397 são de 2026. Permanecem 752 subvenções fora do total, um candidato pendente, 228 elegíveis com valor zero e 9.233 elegíveis em outras situações.

## Tempo e recursos

| Etapa | Segundos |
| --- | ---: |
| Conexão e extensões | 0,533 |
| Leitura e tipagem dos contratos | 2,838 |
| Controles dos contratos | 0,087 |
| Leitura e controles do cadastro | 0,026 |
| Associação e controles | 0,070 |
| Total medido | 3,579 |

O total inclui 0,025 s fora dos blocos cronometrados. A leitura e a tipagem dos contratos consumiram 79,3% do tempo total. O pico de memória residente do processo foi de 1.067,21 MiB (1,04 GiB). A amostragem a cada 200 ms observou máximos de 0 MiB de swap do processo e zero arquivos temporários no diretório monitorado. A amostragem pode perder eventos mais curtos. O RSS inclui memória fora do controle do DuckDB e não representa o consumo do servidor inteiro.

## Conclusão

O teste reproduziu os controles de cardinalidade e valor da US-10 para este corte da Bronze. A execução isolada não mede concorrência, variação entre leituras, materialização completa da Silver, histórico dbt ou escrita Delta. O custo de rede e de processamento não foi separado. Revisão humana pendente.

Próxima medição recomendada — usar o mesmo corte de contratos, cronometrar a carga inicial do snapshot, sua repetição e a transferência para Delta local em área temporária. Conferir chaves e valores após a releitura. Medir a escrita no MinIO separadamente.
