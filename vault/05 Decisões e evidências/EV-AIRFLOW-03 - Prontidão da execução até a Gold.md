---
id: "EV-AIRFLOW-03"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-23"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-23"
ultimo_resumo: "Vinculou a validação posterior do acesso do scheduler ao MinIO."
apoio_ia: "ChatGPT"
resumo: "Verificação do Airflow, acesso ao lake-dev e dependências para executar o SCRUM-128."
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
  - "[PR #32](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/32)"
  - "[[DEC-AIRFLOW-01 - Ordem e retomada da DAG de ingestão]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[EV-AIRFLOW-02 - Métricas por lote e logs de falha]]"
  - "[[product_backlog_building]]"
---

# EV-AIRFLOW-03 - Prontidão da execução até a Gold

## Execução

Em 2026-12-23, por volta das 11h26 no horário de Brasília, a cópia do servidor avançou para `dd94451` (PR #32 integrado). O build da imagem passou com os modos de cópia definidos no Dockerfile. Com zero execuções em andamento, foram recriados somente o servidor de API, o scheduler e o processador de DAGs. O endpoint de saúde registrou os três componentes necessários para esta DAG em estado saudável, incluindo o banco de metadados. O scheduler importou o módulo de métricas da nova imagem.

## Recorte e método

Conferimos o estado da DAG no banco de metadados, o endpoint de saúde interno do MinIO, a presença das variáveis de autenticação no scheduler e os prefixos do bucket `lake-dev`. A consulta autenticada ao bucket usou o perfil do MinIO já configurado no host e executou apenas a verificação do bucket e listagens de objetos. As saídas foram reduzidas a estados, presença de configuração e versões dos logs Delta.

| Critério | Esperado | Observado | Implicação |
| --- | --- | --- | --- |
| DAG implantada | DAG disponível, pausada e com o módulo de métricas | `raw_bronze_lake_dev` registrada, `is_paused=True`, zero disparos e módulo importado | Airflow atualizado com a revisão aprovada. |
| Rede e autenticação do MinIO | Rota interna e credenciais do scheduler configuradas | O MinIO respondeu HTTP 200 dentro do scheduler. Nenhuma das duas variáveis de credenciais estava configurada com valor utilizável | A conectividade passou. Falta acesso autenticado do scheduler ao bucket. |
| Bronze e camadas de saída | Bronze existente e publicação disponível nas camadas posteriores | A leitura autenticada no host encontrou os logs Delta v0 de contratos e unidades. Os prefixos `silver/` e `gold/` em `lake-dev` estavam vazios | As tabelas Bronze são a entrada real confirmada. |
| Encadeamento ponta a ponta | A DAG chama dbt, persiste Silver e reconcilia a Gold antes de ativá-la | O grafo integrado termina em `atualizar_bronze`. A Silver da `main` usa CSVs locais e a Gold consiste em seeds de protótipo | A execução ponta a ponta com dados reais permanece bloqueada. |

## Conclusão

A conferência do SCRUM-128 começou e o ensaio ponta a ponta ainda depende das entregas abaixo. A DAG permanece pausada. Nenhuma ingestão ou escrita no bucket foi feita nesta conferência.

1. **Engenharia:** configurar uma identidade de serviço do Airflow para `lake-dev` e verificar leitura e escrita no escopo necessário com um ensaio isolado.
2. **Dados:** integrar a Silver à leitura de versões Bronze Delta, o snapshot SCD2, a fato e as dimensões Gold e os testes em dados reais. No Jira, os cards de tipagem e SCD2 (SCRUM-129 e 133) estavam em andamento. A construção e a conciliação da Gold (SCRUM-134 a 136) ainda estavam a fazer. Referências: [[US-10 - Silver e cadastro de órgãos]], [[US-11 - Histórico e camada Gold]] e [[US-12 - Testes de qualidade dbt]].
3. **Engenharia e Dados:** incluir no Airflow o dbt, a publicação Delta e o bloqueio de ativação da Gold até a reconciliação. Rodar uma janela real, registrar versões e contagens por camada, conferir chaves únicas, os valores em centavos e os órfãos, e repetir o lote para verificar que a reexecução não altera os totais nem abre versões SCD2 duplicadas. Usar [[Matriz de reconciliação]] para o aceite.

A nota registra a prontidão observada e aguarda revisão humana.

Em 2026-12-23, o acesso do scheduler foi configurado e validado em [[EV-AIRFLOW-04 - Conta de serviço do scheduler no MinIO]].
