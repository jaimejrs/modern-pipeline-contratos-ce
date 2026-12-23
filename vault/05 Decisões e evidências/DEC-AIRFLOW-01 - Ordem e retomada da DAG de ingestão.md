---
id: "DEC-AIRFLOW-01"
tipo: "decisao"
estado: "aprovado"
criado_em: "2026-12-22"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-22"
ultimo_resumo: "Registrou o aceite de DE - Jaime ao desenho do SCRUM-125."
apoio_ia: "ChatGPT"
resumo: "Contrato de execução serial da carga incremental até a publicação validada da Gold no lake-dev."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/decisao"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[SCRUM-125](https://mirlenyalves95.atlassian.net/browse/SCRUM-125)"
  - "[[US-09 - Orquestração no Airflow]]"
  - "[[product_backlog_building]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Q-01 - Escopo e acesso às fontes]]"
  - "[[Q-06 - Buckets e prefixos por ambiente]]"
evidencias:
  - "[[EV-RAW-06 - Retomada e carga histórica Raw]]"
  - "[[EV-BR-02 - Auditoria dos manifestos Raw na Bronze]]"
  - "[[EV-BR-04 - Ensaio de reexecução do MERGE no lake-dev]]"
---

# DEC-AIRFLOW-01 - Ordem e retomada da DAG de ingestão

## Questão e contexto

O SCRUM-125 define o encadeamento que o SCRUM-126 vai implementar. O PBB, Sprint 2, US-09, exige uma execução ponta a ponta via Airflow. A DEC-DELTA-01 define como preservar o histórico e só expor ao consumidor o conjunto de tabelas Gold que passou pela reconciliação.

Na `main` em `bd2960f`, a carga histórica já está conciliada e a Bronze existe em `lake-dev/bronze/contratos` e `lake-dev/bronze/unidades`. O projeto em [transform/](../../transform/README.md) ainda contém a Gold fictícia e um [piloto Silver com CSV local](../../transform/silver_piloto/README.md). A infraestrutura em [compose.yaml](../../compose.yaml) monta a pasta de DAGs e os logs. A execução dos comandos de ingestão e transformação no ambiente do executor ainda precisa ser configurada e testada.

## Opções e impacto

| Alternativa | Efeito | Como verificar |
| --- | --- | --- |
| Serializar a carga por janela e processar as observações por ordem de captura | Uma execução por vez modifica Bronze, estado SCD2 e Gold. O checkpoint identifica a etapa a retomar. | Interromper entre Bronze e Silver e conferir que a próxima observação espera a conclusão da pendente. |
| Sobrepor janelas na execução inicial | Aumenta a disputa por memória e pelo estado persistente do DuckDB. Exigiria ordenar publicações e proteger a escrita concorrente. | Medir memória conjunta, conflitos e ordenação antes de considerar paralelismo. |

## Decisão e validação

Adotar a sequência abaixo para a primeira DAG no `lake-dev`. Identificar cada execução pelo lote, pela janela e pelas versões de entrada. Persistir o progresso fora do repositório e em volume que sobreviva a reinício. O Airflow passa referências e contagens entre tarefas. Cada execução aplica um manifesto de contratos e, quando houver mudança aprovada, um manifesto de unidades. O snapshot processa essa observação antes de a Bronze receber a próxima.

| Ordem | Tarefa | Entrada e saída | Condição para avançar |
| --- | --- | --- | --- |
| 1 | Preparar a execução | Recebe datas inclusivas de assinatura, limite explícito de páginas e, se houver uma nova versão autorizada do CSV, nome do objeto e SHA-256. Registra a identidade da captura e reserva o estado da execução. | Ambiente `lake-dev`, parâmetros válidos e nenhuma execução anterior pendente que escreva nas mesmas tabelas. Sem CSV novo aprovado, registra a versão Bronze do cadastro já validada para uso nesse corte. |
| 2 | Capturar e validar a Raw | Usa o extrator em [raw_pilot.py](../../ingestion/raw_pilot.py) para contratos por janela e para o CSV quando aplicável. Registra as chaves exatas dos manifestos desta execução. | Origem, lote e contagens conferidos, Parquet presente e manifesto `complete`. Uma janela validada com zero linhas pode seguir e não aciona exclusões. Em falha, bloquear a Bronze. |
| 3 | Atualizar e conferir a Bronze | Executa [bronze_merge.py](../../ingestion/bronze_merge.py) para cada manifesto selecionado, por `id` e por `(ano, codigo)`. Registra as versões Delta resultantes das duas tabelas, inclusive a versão do cadastro reutilizado. | Chaves únicas e contagem de inseridas, atualizadas e sem atualização reconciliada com o manifesto. Os modelos a seguir leem as versões Delta registradas. |
| 4 | Construir e testar a Silver | dbt lê as versões da Bronze, tipa e deduplica cadastros antes da associação. Após os testes de entrada, executa o snapshot no DuckDB persistente e testa o SCD2. Publica e confere a Silver em Delta. | Códigos preservados como texto, junção sem multiplicação, associação temporal reconciliada e uma versão aberta por chave de negócio, sem intervalos sobrepostos. Uma falha bloqueia a Gold. |
| 5 | Construir e validar a Gold candidata | Lê a Silver validada, constrói a fato e as dimensões e registra suas versões Delta. Concilia o conjunto de versões no mesmo corte. | Chaves e relacionamentos válidos, contratos elegíveis e valores contratados em centavos reconciliados. Órfãos continuam no total com `sk_orgao = -1`. |
| 6 | Publicar e fechar | Grava manifesto da publicação com versões da fato e das dimensões, corte, lotes e commit. Atualiza a referência ativa somente após os testes e encerra o progresso do lote. | Leitura de conferência recupera o conjunto publicado. Uma falha antes da ativação preserva a publicação anterior. |

### Retentativa e concorrência

- No SCRUM-126, configurar uma execução ativa e uma operação de dados por vez. Impedir que disparos manuais ou uma nova execução após falha ignorem o lote pendente. Usar o mesmo estado e as mesmas referências ao retomar.
- Reservar e persistir a identidade do lote antes de iniciar sua captura para reencontrar o manifesto após uma falha entre a gravação na Raw e o registro do resultado. `raw_pilot.run` gera um novo lote numa nova chamada hoje. O ponto de integração pode usar o prefixo explícito já suportado por `publish_raw`; sua retomada precisa ser verificada na implementação. Reaplicar o mesmo manifesto na Bronze se a falha ocorrer após o MERGE. O mesmo lote não deve abrir nova versão SCD2.
- Após o snapshot, retomar a publicação da mesma saída Silver antes de processar observações mais novas. Se a falha ocorrer durante a escrita da Gold candidata, repetir a partir da mesma Silver e conciliar todas as tabelas candidatas antes de ativar a publicação.
- Validar primeiro uma janela disparada manualmente. Para o agendamento, registrar a última cobertura bem-sucedida de cada janela, inclusive as antigas. A meta aceita na Q-01 é detectar alterações antigas em até sete dias. Medir a cobertura incluindo falhas e retomadas, e definir a verificação para registros que a filtragem por assinatura não alcança. A API não oferece filtro de atualização confirmado no levantamento de fontes.

### Comprovação por card

| Card | Entrega verificável |
| --- | --- |
| SCRUM-126 | Airflow carrega a DAG com a ordem acima. Parâmetros inválidos falham antes de acessar fontes. Retentativa reutiliza a mesma identidade de captura e um segundo disparo não inicia outro escritor. Validar no executor as dependências Python/dbt, os volumes e o acesso ao MinIO. |
| SCRUM-127 | Logs trazem etapa, janela, lote, tentativas, duração, contagens, versões Delta e categoria saneada da falha. Medir pico de RSS e swap no servidor. Segredos e payloads ficam fora dos logs e das mensagens entre tarefas. |
| SCRUM-128 | Uma janela de dados reais chega à Gold validada no `lake-dev`. Reaplicar o mesmo lote deixa chaves, valores e quantidade de versões SCD2 estáveis. Interromper após o snapshot e antes da ativação da Gold e comprovar a retomada, com reconciliação e sem perda da publicação anterior. |

## Aceite

Em 2026-12-22, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa o desenho do SCRUM-125 e autorizou a implementação Raw → Bronze do SCRUM-126.

## Notas afetadas

[[US-09 - Orquestração no Airflow]] · [[US-10 - Silver e cadastro de órgãos]] · [[US-11 - Histórico e camada Gold]] · [[US-12 - Testes de qualidade dbt]] · [[Matriz de reconciliação]].

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-22 | DE - Jaime | ChatGPT | Propôs o encadeamento, as condições de retomada e os testes por card do Airflow. |
| 2026-12-22 | DE - Jaime | ChatGPT | Registrou o aceite explícito do SCRUM-125. |
