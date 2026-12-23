---
id: "EV-AIRFLOW-01"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-22"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-22"
ultimo_resumo: "Registrou o aceite de DE - Jaime à implementação e à validação do SCRUM-126."
apoio_ia: "ChatGPT"
resumo: "Ensaio do SCRUM-126 com o scheduler do Airflow, falha HTTP controlada e Delta no MinIO isolado."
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
  - "[SCRUM-126](https://mirlenyalves95.atlassian.net/browse/SCRUM-126)"
  - "[[DEC-AIRFLOW-01 - Ordem e retomada da DAG de ingestão]]"
  - "[[EV-BR-04 - Ensaio de reexecução do MERGE no lake-dev]]"
---

# EV-AIRFLOW-01 - Validação da DAG Raw Bronze

## Execução

Em 2026-12-22, revisão `f3e47c8`, o scheduler, o processador de DAGs e o servidor de API do Airflow 3.4.0 rodaram com LocalExecutor, PostgreSQL 16 e MinIO isolados no Docker. O bucket de teste foi chamado `lake-dev` e começou com duas tabelas Delta vazias em versão 0. Os dados eram sintéticos e o MinIO do servidor de desenvolvimento ficou fora do ensaio.

## Recorte e método

Uma API HTTP de teste serviu as janelas de assinatura de 03 e 04/06/2024 com duas e uma chaves, respectivamente. Na primeira janela, o servidor retornou três erros HTTP 503 antes do sucesso. O segundo disparo foi enviado enquanto a tarefa Raw da primeira janela aguardava retentativa no Airflow. Conferimos estados e horários no PostgreSQL, manifestos no armazenamento de objetos e chaves nas versões Delta.

| Cenário | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Data impossível e janela invertida | Recusar antes de acessar a fonte | Data impossível rejeitada no disparo. Janela invertida falhou na preparação e deixou as duas tarefas posteriores bloqueadas, com zero chamadas à API. | 0 chamadas indevidas |
| Retentativa no scheduler | Recuperar após esgotar a retentativa do cliente HTTP | Três HTTP 503 na primeira tentativa Raw, uma chamada HTTP bem-sucedida na segunda tentativa da tarefa. | 1 retentativa da tarefa |
| Concorrência | Enfileirar o segundo DagRun até encerrar o primeiro | Primeiro DagRun em execução e segundo em fila durante a retentativa. As janelas concluíram em sequência. | 0 tarefas de janelas distintas sobrepostas |
| Conciliação Raw → Bronze | Um manifesto completo por janela e três chaves distintas no total | 2 manifestos com 2 e 1 registros. Bronze de contratos com 3 chaves, em Delta v2. Cadastro reutilizado em Delta v0. | 0 chaves divergentes |
| Retomada após confirmar o manifesto e falha no MERGE | Reusar o manifesto, bloquear o descarte após iniciar escrita e repetir com a mesma origem | O teste controlado aplicou o MERGE ao mesmo manifesto nas duas tentativas e não gerou outra captura. A retentativa após conclusão retornou o resultado já registrado. | 0 chamadas extras de captura |
| Lote pendente e CSV com hash divergente | Bloquear novo lote com pendência e impedir MERGE com cadastro divergente | Testes controlados bloquearam escrita concorrente e novo DagRun com reserva pendente. Manifesto de CSV com hash diferente do aprovado bloqueou os dois MERGEs. | 0 gravações indevidas |

## Conclusão

Os controles do SCRUM-126 passaram. A imagem foi construída, o `pip check` passou e a suíte executou 29 testes com sucesso. Ruff e a validação do Compose também passaram. A execução integrada reutilizou a tabela de cadastro. O ramo de CSV novo foi conferido no teste controlado de origem; a captura de um novo CSV real permanece fora deste ensaio. O agendamento, as métricas completas e a execução até a Gold seguem seus cards próprios.

O código está em [airflow/dags/raw_bronze.py](../../airflow/dags/raw_bronze.py). As instruções de disparo e recuperação estão em [docs/infra-servidor.md](../../docs/infra-servidor.md).

## Aceite

Em 2026-12-22, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a implementação e a validação do SCRUM-126, incluindo os parâmetros de janela, a retentativa e o controle de concorrência da DAG Raw → Bronze.
