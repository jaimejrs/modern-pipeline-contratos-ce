---
id: "EV-OPS-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-27"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-27"
ultimo_resumo: "Registrou o ensaio do monitor, as fronteiras de acesso e a validação pendente no Ubuntu."
apoio_ia: "ChatGPT"
resumo: "Painel por SSH para observar o consumo de recursos e comparar execuções com opção de análise no Metabase."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
historias:
  - "[[US-02 - MinIO e Airflow]]"
  - "[[US-09 - Orquestração no Airflow]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[EV-AIRFLOW-06 - dbt no Airflow e leitura versionada da Bronze]]"
---

# EV-OPS-01 - Monitoramento do servidor por usuário

## Execução

Ensaio local de desenvolvimento em 27/12/2026, a partir da base `969a89a`. O [guia do monitor](../../monitoramento/README.md) descreve a coleta, a execução e os testes. O PBB, §3, vincula a infraestrutura à US-02 e as métricas da orquestração à US-09. O limite de 8 GB e o isolamento das contas vêm de Infraestrutura, Colaboração Remota e DataOps, §§1 e 2. O Compose define os cinco serviços permanentes. A solicitação da equipe acrescenta a análise por conta e configuração.

O relato da modelagem informa que reduzir o paralelismo de duas para uma thread permitiu concluir uma carga. Falta identificar a consulta, a configuração efetiva do dbt e do DuckDB e o erro saneado. A causa segue em aberto.

## Recorte e método

O host, as sessões e os serviços têm uma amostra a cada dez segundos. O monitor diferencia o UID do login do grupo de controle do contêiner. O histórico detalhado de uma execução exige o medidor no ambiente da carga. O painel local restringe sessões e execuções pelo UID fornecido pelo Linux. A exportação do administrador contém todas as contas, com acesso separado no Metabase.

| Cenário | Esperado | Observado | Diferença | Interpretação |
| --- | --- | --- | --- | --- |
| DuckDB 2.0.1, um milhão de inteiros, uma e duas threads, 128 MiB | 499.999.500.000 em cada rodada | 499.999.500.000 em ambas | 0 | O ensaio sintético confere o total e produz métricas. |
| Metabase v0.66.3.4 com SQLite sintético | 9 cartões | 9 consultas concluídas e painel aberto | 0 | O painel administrativo lê a cópia. |
| Sete dias simulados, 5 serviços e 3 contas, sem execuções | 483.840 leituras de grupos | 483.840 leituras em base de cerca de 31 MiB | 0 | Volume observado apenas no ensaio sintético. |
| Participante e administrador | Ocultar a outra conta do participante | Consulta filtrada e exportação negada ao participante | Conforme | Exercitado localmente com pares de sockets Unix. |

Também foram exercitados o registro de `dbt parse`, o tratamento de erro de processo, a atualização da cópia SQLite e a navegação nas quatro telas em larguras de 390 e 1.430 pixels. O ambiente local não permite abrir o caminho de socket do serviço. O [teste de integração no Linux](../../tests/test_monitoramento.py) cobre a abertura, o envio por subprocesso e a leitura.

## Conclusão

A implementação está em revisão. A implantação no servidor, o túnel de cada conta e a medição das cargas reais continuam pendentes. A proposta mantém o Metabase no computador administrativo e evita uma JVM permanente no servidor. O ensaio não altera a política de memória e não comprova o aceite da US-09.

Para validar, Engenharia deve confirmar os cinco serviços, as contas, a coleta após reinício e o custo do monitor. Análise de Dados deve reproduzir a consulta no ambiente de desenvolvimento com a mesma entrada e registrar duração, maior RSS, erro saneado, threads nas duas camadas e limite efetivo. Conferir a RAM mínima disponível, pressão, swap e variação de OOM no mesmo intervalo. Manter revisão humana e data em aberto até a execução.
