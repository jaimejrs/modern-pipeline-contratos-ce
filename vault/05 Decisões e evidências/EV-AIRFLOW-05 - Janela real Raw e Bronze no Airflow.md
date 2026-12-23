---
id: "EV-AIRFLOW-05"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Registrou o aceite de DE - Jaime à execução real e à conciliação até a Bronze."
apoio_ia: "ChatGPT"
resumo: "Primeira janela real no Airflow do servidor, validada até a Bronze no lake-dev."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-09 - Orquestração no Airflow]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[SCRUM-128](https://mirlenyalves95.atlassian.net/browse/SCRUM-128)"
  - "[[EV-AIRFLOW-03 - Prontidão da execução até a Gold]]"
  - "[[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]]"
  - "[[EV-BR-03 - MERGE e proteção contra lotes antigos]]"
---

# EV-AIRFLOW-05 - Janela real Raw e Bronze no Airflow

## Execução

Em 2026-12-23, às 11h41 no horário de Brasília, o Airflow do servidor, revisão `dd94451`, executou a DAG `raw_bronze_lake_dev` com a conta de serviço aprovada para o `lake-dev`. O disparo `manual__scrum128_bronze_20261223T144128Z` consultou **03/06/2024** como data de assinatura inicial e final, com limite de 10 páginas e reutilização do cadastro de unidades. As tarefas `preparar`, `extrair_raw` e `atualizar_bronze` concluíram na primeira tentativa.

A DAG voltou a ficar pausada após o sucesso do disparo. O controle completo, da leitura inicial à conciliação, durou 31,4 s. Nas métricas das tarefas, a Raw usou pico de RSS de 376,65 MiB e swap amostrada de 0 MiB. A Bronze registrou pico de RSS de 3.343,77 MiB e swap amostrada de 10,08 MiB.

## Recorte e método

O manifesto do lote `7ca331fed36f4cf6884d992d62a7bc15` foi consultado diretamente no MinIO. A auditoria conferiu a janela, o status `complete`, o tamanho e o rodapé do Parquet declarado. O conteúdo de cada registro foi normalizado e comparado por `id` e hash entre o Parquet Raw e as versões Delta antes e depois da janela. A versão final também foi conferida quanto à linhagem do lote. Nenhuma linha nominal foi registrada.

| Cenário | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| API, manifesto Raw, Parquet Raw e chaves na Bronze | Contagens iguais na mesma janela | 218 em cada etapa. A API retornou 3 páginas e a Raw publicou 1 arquivo Parquet e 1 manifesto completo | 0 |
| Conciliação da janela por `id`, conteúdo e linhagem | Cobertura completa e sem duplicatas | 218 chaves únicas. Nenhuma chave ausente, extra ou duplicada no recorte. Nenhuma divergência de conteúdo ou de lote | 0 |
| MERGE de contratos | Aumento de linhas igual ao número de inserções | 0 inserções e 218 atualizações da observação e da linhagem. Nenhuma alteração no conteúdo comparado ao snapshot anterior | 0 linhas novas |
| Bronze de contratos | Preservar o total de contratos na reaplicação da janela | 636.943 antes e depois. Delta v0 → v1 | 0 linhas |
| Bronze de unidades | Reutilizar a versão do cadastro sem nova captura | 5.023 antes e depois. Delta v0 → v0 | 0 linhas |

## Conclusão

A janela real foi conciliada até a Bronze e a DAG foi confirmada pausada. A execução comprova Raw e Bronze no Airflow com dados reais. O aceite ponta a ponta do SCRUM-128 depende da transformação Silver, da Gold e das verificações listadas na [[EV-AIRFLOW-03 - Prontidão da execução até a Gold]].

## Aceite

Em 2026-12-23, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a execução da janela de 03/06/2024 no lake-dev e a conciliação dos 218 contratos da API até a Bronze. O aceite cobre esse recorte da US-09 e a conferência registrada nesta evidência.
