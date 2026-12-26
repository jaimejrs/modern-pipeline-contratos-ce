---
id: "DEC-DELTA-01"
tipo: "decisao"
estado: "proposto"
criado_em: "2026-12-13"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou o MERGE incremental em escala e separou o ensaio da implementação definitiva."
apoio_ia: "ChatGPT"
resumo: "Raw em Parquet imutável, tabelas Bronze, Silver e Gold em Delta Lake no MinIO e leitura de uma publicação consistente no BI."
tags:
  - "projeto/conecta-bi"
  - "tema/decisao"
  - "tema/medalhao"
  - "area/engenharia"
  - "area/dados"
  - "area/bi"
questao: "[[Q-07 - Consumo da Gold e formatos do Power BI]]"
substitui: ""
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "DE - Jaime, orientação de arquitetura em 13/12/2026"
evidencias:
  - "[[EV-BR-09 - Capacidade de leitura e associação da Bronze]]"
  - "[[EV-DELTA-07 - MERGE incremental e reaplicação na Silver]]"
  - "[[EV-DELTA-06 - Snapshot e escrita no MinIO em escala]]"
  - "[[EV-DELTA-05 - Snapshot e escrita local em escala]]"
  - "[[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]]"
  - "[[EV-DELTA-03 - Falha e retomada da publicação da Gold]]"
  - "[[EV-DELTA-02 - Escrita e leitura no scheduler e MinIO]]"
  - "[[EV-DELTA-01 - Ensaio local de versões Silver e Gold]]"
  - "[[EV-MOD-01 - Ensaio de associação e totais]]"
  - "[[EV-RAW-01 - Execução do piloto de ingestão Raw]]"
---

# DEC-DELTA-01 - Persistência Delta e publicação da Gold

## Questão e contexto

Em 13/12/2026, DE - Jaime escolheu **Parquet imutável na Raw e tabelas Delta Lake na Bronze, Silver e Gold**. A escolha vale para as tabelas persistidas no MinIO. Views e consultas intermediárias não precisam de diretórios próprios. A arquitetura original, §3, admite Delta ou Parquet para a Silver. Esta decisão especifica o formato e atualiza a orientação de acesso à Gold do guia de infraestrutura, §3, passo 4. Os documentos originais continuam como referência histórica.

A orientação foi confirmada nesta sessão. A nota segue proposta para revisão no PR. A integração definitiva, os testes de recuperação e a escolha do conector do Power BI estão pendentes. EV-RAW-01 trata do piloto Raw. EV-MOD-01 demonstra cardinalidade em memória. Nenhuma dessas evidências comprova gravação Delta em produção.

## Opções e impacto

| Opção | Efeito no Conecta BI | Como comparar |
| --- | --- | --- |
| Publicar arquivos Parquet avulsos | Exige controlar por conta própria quais arquivos formam cada versão ao corrigir contratos. | Reprocessar uma janela e comparar os arquivos ativos e as chaves. |
| Persistir tabelas Delta | O log identifica os arquivos de cada versão e permite alterações transacionais por tabela. Exige leitores compatíveis, retenção e manutenção. | Interromper uma atualização e conferir a leitura anterior e a retomada. |

## Decisão e validação

### Responsabilidades e gravação

O Airflow ordena as etapas e registra as versões. O dbt com DuckDB prepara os modelos, as verificações e a linhagem. O escritor previsto para operações Delta no MinIO é o `delta-rs`. A prova de conceito deve validar a transferência em lotes entre os componentes e registrar as versões de cada ferramenta. A escrita externa do snapshot requer teste específico.

| Camada e objeto lógico | Unidade de persistência | Operação prevista |
| --- | --- | --- |
| Raw de contratos e unidades | Parquet imutável por lote | Preservar a captura e fechar o manifesto antes de promover. |
| Bronze de contratos e unidades | Delta por fonte | `MERGE` por ISN e por (ano, código da UG), respectivamente, conforme proposta de chave da DEC-MOD-01. |
| Silver de instrumentos e fornecedores | Delta por entidade | `MERGE` por chave de negócio validada. Não expor o documento do fornecedor na Gold. |
| Silver de unidades e órgãos | Duas tabelas Delta com chaves por exercício e grãos distintos | `MERGE` por (ano, código da UG) e por (ano, código do órgão). Recalcular os grupos afetados quando o cadastro mudar. |
| Silver de histórico | Delta por versão do instrumento | Preservar o SCD2 e a origem da mudança. Fechar a versão anterior e abrir a nova em uma única gravação transacional do histórico. |
| Silver de quarentena | Delta por ocorrência | Inserir só ocorrências inéditas por lote, localização e motivo. |
| Silver de elegíveis | View sobre versões identificadas | Escolher a posição no corte antes de aplicar tipo, período e vínculos. |
| Gold de órgãos e fornecedores | Delta por dimensão | `MERGE` com chaves substitutas estáveis. Manter as sentinelas. |
| Gold de tempo | Delta com um dia por linha | Estender o calendário ou reconstruí-lo preservando as chaves. |
| Gold de contratos | Delta com uma linha por ISN elegível | Atualizar, inserir e retirar do estado corrente os ISNs cuja inelegibilidade foi confirmada. |

A ausência em uma revarredura parcial não confirma exclusão. Se um instrumento for reclassificado como despesa, retirar sua linha da fato corrente e preservar as versões na Silver. Quando uma UG ou um órgão mudar, recalcular também os vínculos dos contratos afetados, mesmo que o conteúdo da API permaneça igual.

### Histórico de negócio e recuperação técnica

O PBB, US-11, prevê snapshots dbt para o SCD2. O plano inicial é testar o snapshot em estado persistente do DuckDB e publicar as versões resultantes na tabela Delta com `delta-rs`. A Silver Delta será o histórico consumido pela Gold. O estado de trabalho do dbt precisa de backup e de um procedimento testado de retomada. Não presumir que uma configuração de formato basta para executar snapshots em uma tabela Delta externa.

Processar cada lote completo na ordem observada. Se a gravação Delta falhar depois do snapshot, repetir a publicação do mesmo conjunto de versões antes de avançar. Comparar o identificador de versão e os intervalos para evitar abertura duplicada. Guardar o instante observado e o de processamento separadamente. O histórico técnico de commits Delta auxilia na recuperação durante a retenção. As versões SCD2 continuam como linhas consultáveis após a manutenção dos arquivos antigos.

### Uma publicação para o Power BI

1. Registrar o lote, o commit de transformação e as versões de entrada. Serializar a escrita por tabela na primeira implementação.
2. Gravar as dimensões e a fato candidatas. Capturar a versão Delta de cada tabela. Um commit individual não torna a estrela inteira consistente.
3. Testar as versões candidatas em conjunto. Conferir chaves, linhas, valores em centavos e órfãos no mesmo recorte da [[Matriz de reconciliação]].
4. Após sucesso, gravar um manifesto imutável por publicação com identificador, corte, lotes, commit e mapa de tabela para versão Delta. Atualizar a referência da publicação ativa em uma única operação. Em caso de falha, manter a referência anterior.
5. Fixar um identificador de publicação para todo o refresh. A camada SQL deve ler as versões do manifesto usando o protocolo Delta. Se o conector exigir uma extração, gerá-la automaticamente a partir dessas versões e identificá-la pelo mesmo ID. A escolha e o teste do caminho ficam em [[Q-07 - Consumo da Gold e formatos do Power BI]].

A leitura por curinga de arquivos Parquet dentro de uma tabela Delta pode somar arquivos substituídos. O exemplo antigo de sincronização do guia só se aplica a uma exportação controlada da publicação. Para reverter, selecionar uma publicação anterior integral ainda disponível e reconciliá-la antes do refresh.

### Prova de conceito em desenvolvimento

[[EV-DELTA-01 - Ensaio local de versões Silver e Gold]] registra a comparação dos cortes sintéticos em disco local. [[EV-DELTA-02 - Escrita e leitura no scheduler e MinIO]] confirmou a escrita e a releitura versionada no prefixo isolado do MinIO com dados sintéticos. A [[EV-DELTA-03 - Falha e retomada da publicação da Gold]] demonstrou o bloqueio da publicação parcial com leitor por manifesto e um escritor. A [[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]] registrou a recuperação do snapshot em DuckDB e sua publicação idempotente em Delta após interrupção controlada. A [[EV-BR-09 - Capacidade de leitura e associação da Bronze]] mediu a leitura e a associação dos dados reais em 3,579 s.

A [[EV-DELTA-05 - Snapshot e escrita local em escala]] confirmou o snapshot reduzido e a escrita local sobre 636.943 ISNs reais. A [[EV-DELTA-06 - Snapshot e escrita no MinIO em escala]] reproduziu os controles no prefixo de validação do MinIO em 14,437 s. A [[EV-DELTA-07 - MERGE incremental e reaplicação na Silver]] confirmou o fechamento e a abertura em um commit, com reaplicação idempotente de uma correção simulada. A comparação usou snapshots completos. Permanecem pendentes a integração ao modelo definitivo, a recuperação do estado após perda do contêiner e o consumo pelo Power BI.

| Ensaio | Resultado esperado e evidência |
| --- | --- |
| Escrita e leitura no MinIO | Gravar com o escritor escolhido e ler com DuckDB uma versão específica. Registrar versões dos pacotes, protocolo e esquema, inclusive decimais e zeros iniciais. |
| Repetição e correção | Repetir a entrada e depois alterar um único valor. Esperar uma só versão aberta, sem sobreposição, com efeito igual à diferença do valor na fato. |
| Falha parcial | Interromper após o snapshot e, em outro teste, entre dimensão e fato. Retomar sem duplicação. O BI deve continuar vendo a publicação anterior até a troca. |
| Reclassificação e cadastro | Tornar um ISN inelegível e depois corrigir o cadastro de um órfão. Confirmar retirada seletiva, preservação do histórico e reatribuição do órgão sem alterar o valor do contrato mantido. |
| Consumo e restauração | Atualizar o Power BI sem intervenção em arquivos. Restaurar a publicação em um prefixo isolado e repetir a conciliação em SQL. |
| Capacidade | Medir tempo, pico de memória, swap, espaço e quantidade de arquivos no servidor de 8 GB. Ajustar lotes, concorrência e compactação pelos resultados. |

Antes de definir a retenção e executar `VACUUM`, considerar a duração de leitores, retomadas e reversões. Conservar os arquivos e logs necessários às publicações protegidas e testar restauração independente. A política de limpeza do MinIO deve respeitar o protocolo da tabela. [[US-24 - Release e backup da Gold]]

Registrar os ensaios executados com [[Modelo - Evidência de validação]]. A comprovação das versões do adaptador, a matriz de caminhos e o mecanismo de atualização do painel ficam em aberto.

## Notas afetadas

[[Arquitetura e stack]] · [[Camadas e metadados de carga]] · [[DEC-MOD-01 - Modelo Silver e Gold]] · [[Regras de integração e histórico]] · [[Operação colaborativa e DataOps]] · [[Q-06 - Buckets e prefixos por ambiente]] · [[Q-07 - Consumo da Gold e formatos do Power BI]] · [[US-11 - Histórico e camada Gold]] · [[US-14 - Conexão oficial do Power BI]]

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-13 | DE - Jaime | ChatGPT | Escolha dos formatos, estratégia de publicação e plano de prova de conceito. |
| 2026-12-26 | DE - Jaime | ChatGPT | Vínculo com a evidência local de leitura por versão e limites do teste. |
| 2026-12-26 | DE - Jaime | ChatGPT | Registro dos resultados do scheduler e do MinIO na EV-DELTA-02. |
| 2026-12-26 | DE - Jaime | ChatGPT | Registro da retomada sintética da Gold e dos limites do ensaio na EV-DELTA-03. |
| 2026-12-26 | DE - Jaime | ChatGPT | Vínculo com a EV-DELTA-04 e limites da retomada entre processos. |
| 2026-12-26 | DE - Jaime | ChatGPT | Registro da primeira medição de leitura na EV-BR-09. |
| 2026-12-26 | DE - Jaime | ChatGPT | Medição do snapshot reduzido e da escrita Delta local na EV-DELTA-05. |
| 2026-12-26 | DE - Jaime | ChatGPT | Comparação dos ensaios em escala no disco e no MinIO pela EV-DELTA-06. |
| 2026-12-26 | DE - Jaime | ChatGPT | Vínculo com a EV-DELTA-07 e limite da detecção de mudanças por comparação integral. |
