---
id: "EV-AIRFLOW-02"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Registrou o aceite de DE - Jaime à implementação e à validação do SCRUM-127."
apoio_ia: "ChatGPT"
resumo: "DAG pausada no servidor e métricas de sucesso e falha validadas em Airflow isolado."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
historias:
  - "[[US-09 - Orquestração no Airflow]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[SCRUM-127](https://mirlenyalves95.atlassian.net/browse/SCRUM-127)"
  - "[PR #31](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/31)"
  - "[[DEC-AIRFLOW-01 - Ordem e retomada da DAG de ingestão]]"
  - "[[EV-AIRFLOW-01 - Validação da DAG Raw Bronze]]"
---

# EV-AIRFLOW-02 - Métricas por lote e logs de falha

## Execução

Em 2026-12-23, o servidor foi atualizado para a revisão `b353792`. Após confirmar zero execuções ativas, foram recriados o servidor de API, o scheduler e o processador de DAGs. O Airflow listou `raw_bronze_lake_dev` com `is_paused=True`. O endpoint de saúde retornou scheduler, processador de DAGs e banco de metadados saudáveis.

O primeiro build no servidor falhou porque o arquivo de dependências tinha modo 0600 e o instalador da imagem executa como usuário Airflow. O build e a atualização passaram após ajustar a leitura dos arquivos públicos copiados. O commit `5a89e85` fixa os modos de cópia dentro da imagem nos próximos builds.

## Recorte e método

A versão `564c66b` do SCRUM-127 foi executada em Airflow 3.4.0 com LocalExecutor, PostgreSQL e MinIO descartáveis. A API simulada serviu duas janelas com três contratos ao todo. A primeira janela recebeu três HTTP 503 antes de ser retomada. Conferiram-se os eventos JSON no log da tarefa, os estados de tentativa no Airflow e as chaves Delta no bucket isolado. Marcadores sintéticos foram usados nos dados de entrada, na resposta HTTP de erro e nos testes de saída direta dos clientes.

| Cenário | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Logs por lote | Emitir janela, fonte, lote, duração e tentativa. Conciliar Raw e Bronze | 2 capturas e 2 MERGEs para os 3 contratos. As duas versões Delta da Bronze foram 1 e 2, com 3 inserções e nenhuma atualização. | 0 contratos divergentes |
| Retentativa e falha | Categoria saneada e mesma identidade de captura na retomada | Uma falha de lote em `origem_transitoria` na tentativa 1. A tentativa 2 encerrou a mesma captura. | 0 lotes adicionais |
| Privacidade do log | Excluir os marcadores do payload, da resposta de erro e da configuração | 0 marcadores brutos detectados nos logs do Airflow. Testes também verificaram a supressão de stdout, stderr, escrita no descritor e log do cliente. | 0 marcadores detectados |
| Recursos da tarefa | Registrar duração, pico de RSS e swap atual do processo | 8 eventos de tarefa, com pico máximo de RSS de 377,2 MiB e swap amostrado de 0 MiB no ensaio isolado. | Sem medição de lote real no servidor |

## Conclusão

A DAG da revisão integrada está disponível e pausada no servidor. A implementação das métricas permanece na branch de trabalho e foi validada em ambiente isolado. Ruff, build da imagem, `pip check` e 31 testes passaram. Na configuração do scheduler do servidor, as duas variáveis de credenciais do MinIO estavam sem valor válido durante a atualização. Configure o acesso antes do primeiro disparo real para medir uso de memória e swap nesse ambiente.

O formato dos eventos e os passos de operação estão em [docs/infra-servidor.md](../../docs/infra-servidor.md).

## Aceite

Em 2026-12-23, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a implementação e a validação do SCRUM-127, incluindo as métricas por lote, as categorias de falha e a verificação dos logs saneados no ensaio isolado.
