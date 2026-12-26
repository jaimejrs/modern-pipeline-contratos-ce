---
id: "DEC-MOD-01"
tipo: "decisao"
estado: "proposto"
criado_em: "2026-12-13"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Corrigiu a chave do MERGE Bronze e vinculou a auditoria de id e isn_sic nas versões v0 e v1."
apoio_ia: "ChatGPT"
resumo: "Silver com histórico por ISN e cadastro anual. Gold com uma linha por instrumento elegível e três dimensões."
tags:
  - "projeto/conecta-bi"
  - "tema/decisao"
  - "tema/modelagem"
  - "area/dados"
questao: "[[Q-02 - Grão, chaves e versão da fato]]"
substitui: ""
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[Enunciado pesquisável]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
  - "[[DEC-US06-MOCK-01 - Contrato da Gold sintética]]"
  - "[[Regras de integração e histórico]]"
evidencias:
  - "[[EV-BR-05 - Validação histórica de id e isn_sic]]"
  - "[[EV-MOD-01 - Ensaio de associação e totais]]"
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
---

# DEC-MOD-01 - Modelo Silver e Gold

## Questão e contexto

**Cada linha da fato representa um instrumento elegível identificado por `isn_sic`, na última versão válida conhecida no corte da publicação, atribuído ao mês da assinatura.** A série mostra a posição mais recente agrupada por assinatura. Correções podem alterar meses anteriores. Uma visão de como a carteira era conhecida no passado exige consultar o histórico em um corte explícito.

O caso, pp. 3–4, exige preservar valores, zeros, órfãos e histórico sem dupla contagem. A arquitetura, §§3–4, e o PBB, US-05, US-10 e US-11, situam os snapshots na Silver e a estrela na Gold. As escolhas de campos e parâmetros abaixo são propostas para revisão da equipe. [[EV-MOD-01 - Ensaio de associação e totais]] contém o SQL e os resultados de 13/12/2026.

## Opções e impacto

| Escolha | Motivo e consequência |
| --- | --- |
| ISN como chave de negócio | A Bronze contém 636.943 ISNs distintos por corte em v0 e v1. Os 218 instrumentos reobservados mantiveram o vínculo com o ID de origem (EV-BR-05). O número de contrato falta nos 111 rateios da nova amostra. Preservar também o ID de origem para detectar mudanças de identidade. |
| Órgão e unidade gestora em consultas independentes | A junção direta com o CSV gerou 129.336 linhas para 362 instrumentos. Exigir o par como condição de órgão perderia um vínculo válido em 2024. |
| Histórico de instrumentos na Silver e posição corrente na Gold | Somar versões antigas e novas inflaria a contratação. Os cadastros anuais preservam o exercício informado sem inventar datas de mudança. |
| Valor de contratação original e assinatura | O valor original coincidiu em 600 linhas. Em 14, o atualizado diferiu. O início mudou o mês de três elegíveis. Valores pagos exigem outra fonte conciliada. |

## Decisão e validação

### 1. Fluxo físico e ordem da carga

A Raw preserva as capturas imutáveis em Parquet. A Bronze Delta mantém os campos da origem e os metadados `_loaded_at`, `_source_file`, `_batch_id` e `_record_hash`. O MERGE usa `id` nos contratos e `(ano, codigo)` no cadastro. A Silver extrai `isn_sic` de `payload_json` como chave de negócio proposta e preserva `id` para rastreabilidade. [[EV-BR-05 - Validação histórica de id e isn_sic]] Validar conflitos do mesmo lote antes do MERGE. A correspondência 1:1 de campos não implica conservar uma linha por reextração na Bronze.

Processar lotes completos em ordem de observação. Após cada MERGE da API, concluir o snapshot antes de avançar para outra atualização das mesmas chaves. Se falhar, retomar esse lote. Reprocessamentos antigos isolados não podem substituir o estado mais recente. Reconstruções históricas devem reproduzir os lotes em ordem a partir da Raw. Revarrer apenas uma janela não autoriza excluir registros ausentes.

Usar dbt com DuckDB e um único escritor para o estado persistente dos snapshots e mapas de chaves, com cópia de segurança. Persistir as tabelas Silver e Gold em Delta Lake no MinIO. Usar o escritor delta-rs e validar a integração com os snapshots dbt conforme [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. Manter intermediários simples como views. Liberar um manifesto com as versões Delta das dimensões e da fato após os testes. Evitar um arquivo por órgão ou gestora. O destino do Power BI e os prefixos de ambiente seguem Q-06 e Q-07.

### 2. Silver por entidade e por período

Separar atributos que dependem de chaves diferentes. Usar a 3FN para orientar essa separação, sem decompor tipos, modalidades ou situações apenas por se repetirem.

| Objeto no esquema silver | Grão e chave | Conteúdo e regra |
| --- | --- | --- |
| `instrumentos` | Uma linha aceita por `isn_sic` | Todos os tipos, inclusive despesas. ID da API, número opcional, códigos, fornecedor, datas, valores, situação, tipo e origem. |
| `instrumentos_hist` | Uma versão observada por ISN e início técnico | Snapshot SCD2 dos atributos do instrumento antes do enriquecimento. Identificador de versão, início, fim e lote. |
| `unidades_gestoras_ano` | Uma linha por `(ano, codigo)` | Título, sigla, tipo de UG, gestão e `codigoorgao` do cadastro. A unidade pode mudar de órgão entre exercícios. |
| `orgaos_ano` | Uma linha por `(ano, codigoorgao)` | Projeção dos códigos válidos, quantidade de UGs, títulos distintos e procedência do rótulo. |
| `fornecedores` | Uma identidade por documento normalizado válido | Documento textual restrito, identificador interno estável e nome de exibição permitido. Preservar grafias e códigos de origem nos instrumentos. |
| `contratos_elegiveis` | Uma linha por ISN no corte | View que seleciona a versão, aplica a população e faz as duas associações anuais. Expõe os motivos de divergência. |
| `quarentena` | Um registro de origem por lote, localização e motivo | Referência à origem, campo, motivo, severidade e resultado de tratamento. Não reproduzir documentos pessoais nos logs. |

#### Esquema lógico da Silver

A leitura começa em `instrumentos`. O histórico guarda as versões observadas de cada ISN. Para um corte fixo, a view `contratos_elegiveis` seleciona uma versão por ISN, aplica a regra de tipo e consulta os cadastros. O diagrama mostra os campos principais do modelo proposto. As chaves são lógicas e os campos marcados com PK na mesma entidade formam uma chave composta.

```mermaid
erDiagram
    instrumentos ||--|{ instrumentos_hist : "versões por ISN"
    instrumentos_hist ||--o| contratos_elegiveis : "versão no corte"
    unidades_gestoras_ano o|..o{ contratos_elegiveis : "ano e gestora"
    orgaos_ano o|..o{ contratos_elegiveis : "ano e órgão da API"
    fornecedores o|..o{ contratos_elegiveis : "identidade validada"

    instrumentos {
        varchar isn_sic PK
        varchar id_origem
        varchar num_contrato
        varchar descricao_tipo
        varchar cod_gestora
        varchar cod_orgao
        varchar documento_fornecedor
        date data_assinatura
        decimal valor_contrato
    }
    instrumentos_hist {
        varchar dbt_scd_id PK
        varchar isn_sic FK
        timestamp dbt_valid_from
        timestamp dbt_valid_to
        varchar _batch_id
        varchar descricao_situacao
        date data_termino
        decimal valor_contrato
    }
    contratos_elegiveis {
        varchar isn_sic PK
        varchar dbt_scd_id FK
        date data_assinatura
        int ano_referencia
        varchar cod_gestora
        varchar cod_orgao
        varchar id_fornecedor
        boolean gestora_encontrada
        boolean orgao_encontrado
        decimal valor_contrato
    }
    unidades_gestoras_ano {
        int ano PK
        varchar codigo PK
        varchar codigoorgao
        varchar titulo
        varchar sigla
    }
    orgaos_ano {
        int ano PK
        varchar codigoorgao PK
        int quantidade_ugs
        int titulos_distintos
        varchar origem_rotulo
    }
    fornecedores {
        varchar id_fornecedor PK
        varchar documento_normalizado UK
        varchar nome_exibicao
    }
    quarentena {
        varchar _batch_id PK
        varchar localizacao_origem PK
        varchar motivo PK
        varchar campo
        varchar severidade
        varchar tratamento
    }
```

- **Histórico.** Cada versão conserva os atributos de negócio da época. A combinação de `isn_sic` e `dbt_valid_from` deve ser única. A view usa o valor, os códigos e a assinatura da versão selecionada.
- **Cadastros.** A view deriva `ano_referencia` de `data_assinatura`. Cada vínculo tracejado admite zero ou uma correspondência por instrumento. A projeção de `unidades_gestoras_ano` por `(ano, codigoorgao)` gera `orgaos_ano`. A view busca o órgão pelo código da API mesmo quando falta a gestora.
- **Quarentena.** Uma rejeição pode ocorrer antes da identificação do ISN ou da unidade. Por isso a rastreabilidade usa lote, localização na origem e motivo, sem vínculo obrigatório com as entidades aceitas.

**Correspondência com o [piloto dbt](../../transform/silver_piloto/MODELO_LOGICO.md).** O piloto usa `contratos_para_snapshot` como entrada aceita, `snap_contratos` como histórico e `contratos_correntes` como posição aberta. Em `orgaos_ano`, o piloto chama `codigoorgao` de `cod_orgao`. A saída `contratos_associados` ainda inclui despesas. A seleção de elegíveis, o cadastro de fornecedores e a quarentena persistente fazem parte do desenho proposto. [[EV-MOD-02 - Associacao anual da Silver piloto]]

**Tipos e rejeições.** Usar VARCHAR para ISN, número, códigos e documentos. Aparar espaços e conferir seis dígitos para gestora e oito para órgão e secretaria. Preservar zeros. Só recompor zeros se a perda estiver demonstrada, sem truncar. Converter valores para DECIMAL(18,2) sem arredondamento silencioso, datas de negócio para DATE pelo dia da fonte e instantes técnicos para UTC. Tratar ano 0001 como ausência sinalizada. ISN, assinatura ou valor inválidos e conflitos no mesmo lote impedem a promoção do registro. Bloquear a publicação se houver conflito pendente que possa alterar o total. Nunca imputar valor zero. Datas opcionais ausentes não excluem o instrumento.

**Versões.** Usar snapshot por `isn_sic` com comparação dos atributos de negócio normalizados, incluindo tipo, códigos, fornecedor, valores, situação, assinatura, início, términos e rescisão. Excluir alterações puramente técnicas, rótulos externos e metadados de carga. Preservar o instante da observação e o de processamento separados. Para o corte técnico T, aceitar início ≤ T e fim ausente ou T < fim. A versão corrente tem fim aberto. Repetir a mesma entrada não cria versão. Uma correção em um cadastro não gera uma mudança fictícia no contrato. A vigência contratual tem seus próprios campos.

**População.** Selecionar a versão antes de filtrar tipo ou período. Incluir `CONTRATO` e `CONTRATO DE RATEIO`. Excluir das medidas contratuais `DESPESA SEM CONTRATO` e `DESPESA.SEM.INSTRUMENTO.CONTRATUAL`. Classificar novos tipos para revisão. Preservar vencidos e rescindidos no histórico de contratações. A posição atualizada do concedente fica separada do valor contratado.

### 3. Associação anual e qualidade

Para cada versão elegível, usar o ano de assinatura como exercício de referência. É uma convenção de análise a validar. Se houver nova edição do CSV, usar a edição aceita no corte, guardando o hash do arquivo. Duplicatas idênticas podem ser consolidadas. Divergências da mesma unidade no mesmo ano requerem revisão. Várias unidades com o mesmo órgão são válidas.

1. Relacionar por igualdade textual de ano e `cod_orgao = codigoorgao` com `orgaos_ano`, usando LEFT JOIN. Código ausente, inválido ou sem par recebe `sk_orgao = -1` e motivo separado. Preservar o valor e os códigos recebidos.
2. Usar outro LEFT JOIN por ano e `cod_gestora = codigo` com `unidades_gestoras_ano`. Registrar se a UG existe e se seu órgão coincide com o da API. Preservar um órgão válido mesmo se a UG faltar. Nenhuma substituição automática por secretaria, órgão da UG ou outro exercício.
3. O título do CSV descreve a unidade gestora. Para os órgãos encontrados, usar o código como rótulo estável até validar a descrição institucional. Guardar títulos únicos apenas como candidatos, sinalizar ambiguidades e usar um mapeamento validado por ano e órgão para os nomes oficiais. Não escolher a primeira UG. Um código encontrado sem nome oficial continua fora do indicador de órfãos.
4. Normalizar `plain_cpf_cnpj_financiador` como texto, conferir comprimento e dígitos verificadores. Usar uma chave interna por documento válido. Para ausentes ou inválidos usar fornecedor desconhecido, discriminar o motivo e preservar o contrato. Evitar agrupar por nome ou código de financiador. Não expor CPF na Gold.

### 4. Gold dimensional

```mermaid
erDiagram
    dim_orgaos ||--o{ fct_contratos : sk_orgao
    dim_fornecedores ||--o{ fct_contratos : sk_fornecedor
    dim_tempo ||--o{ fct_contratos : sk_tempo
    fct_contratos {
        bigint sk_contrato PK
        varchar isn_sic UK
        bigint sk_orgao FK
        bigint sk_fornecedor FK
        int sk_tempo FK
        decimal valor_contratado
        date data_fim_vigencia
    }
    dim_orgaos {
        bigint sk_orgao PK
        int ano
        varchar codigo_orgao
        varchar nome_orgao
    }
    dim_fornecedores {
        bigint sk_fornecedor PK
        varchar codigo_fornecedor
        varchar nome_fornecedor
    }
    dim_tempo {
        int sk_tempo PK
        date data UK
        varchar ano_mes
    }
```

| Objeto no esquema gold | Contrato para o Power BI |
| --- | --- |
| `fct_contratos` | Uma linha por ISN elegível. Chave estável por ISN, três FKs obrigatórias, `cod_gestora`, `cod_orgao`, `descricao_tipo`, `descricao_situacao`, `data_assinatura`, `data_inicio`, `data_fim_vigencia` de `data_termino`, `data_rescisao`, `valor_contratado` de `valor_contrato`, motivo do vínculo e referência à versão Silver. |
| `dim_orgaos` | Chave estável por ano e código, mais uma única linha global de chave -1, “Órgão Não Encontrado”. A chave de agrupamento entre anos é o código de órgão, com validação de continuidade. Não contar SKs anuais como órgãos distintos. |
| `dim_fornecedores` | Chave estável por identidade, código interno não nominal, nome autorizado ou rótulo protegido. Uma linha -1 para desconhecido. Separar esse grupo no ranking. |
| `dim_tempo` | Um dia por linha, calendário contínuo, chave inteira AAAAMMDD, data, ano, trimestre, mês e ano-mês. Cobrir assinatura e vigências conhecidas. |

Mapas de SK persistentes evitam renumeração entre cargas. Usar filtros unidirecionais 1:N da dimensão para a fato. A assinatura é a relação ativa. Para vencimentos, usar filtro próprio de término independente do período de assinatura, salvo restrição explícita do usuário.

**Transição do protótipo.** Mapear `mock_fct_contratos`, `mock_dim_orgao`, `mock_dim_fornecedor` e `mock_dim_tempo` aos objetos acima. Manter os nomes das chaves e medidas da fato. A dimensão real de órgão não terá uma única `codigo_gestora` por órgão. Usar `fct_contratos.cod_gestora` para o detalhe. O calendário real é contínuo. Não misturar seeds e dados reais. Uma dimensão de UG só será necessária se houver demanda por análise dos atributos da unidade.

### 5. Indicadores e aprovação

| Pergunta do caso, p. 4 | Regra proposta |
| --- | --- |
| IND-01 · Total | Somar `valor_contratado` uma vez por ISN. Manter órfãos no total. |
| IND-02 · Órgãos | Mesma soma por órgão, com categoria explícita para não encontrado. Manter agrupamento pelo código e sinalizar descrições pendentes. |
| IND-03 · Fornecedores | Contar ISNs distintos e somar a mesma medida por identidade. |
| IND-04 · Evolução | Quantidade e valor por ano-mês da assinatura. |
| IND-05 · Vencimentos | Exibir data de referência D e horizonte N configurável. Proposta inicial de D até D+30 inclusive, usando o dia local de Fortaleza como padrão. Exigir início até D, situação vigente ou em execução normal e ausência de rescisão até D. Excluir término nulo ou inválido só desta lista. Para cortes históricos, usar a posição conhecida na data, se disponível. |
| IND-06 · Órfãos | Contar ISNs distintos com `sk_orgao = -1` e exibir valor associado. Monitorar divergência de UG e rótulo pendente separadamente. |

**Aceite antes da publicação.** Comparar Bronze elegível, Silver corrente, Gold e BI para o mesmo lote, data e filtros. Exigir igualdade de conjuntos de ISN, linhas, contagem distinta, valor em centavos e conjunto de órfãos. Reconciliar entradas com elegíveis, exclusões e rejeições. Testar integridade das FKs, uma versão aberta por ISN e nenhum intervalo sobreposto. Reexecutar um lote e alterar um instrumento em seguida. No segundo teste, só a diferença da alteração deve aparecer na soma corrente. Ensaiar D−1, D, D+30, D+31, nulo, prorrogação e rescisão. O alerta de órfãos não remove valores.

A EV-BR-05 confirma o vínculo 1:1 entre as chaves nos dois cortes completos da Bronze, com 218 reobservações sem alteração de negócio. Faltam testar uma correção com SCD2, validar as associações no período completo, mapear os nomes oficiais e conciliar os resultados com o painel. Revisão de Engenharia, Dados e BI pendente. Não há aprovação registrada para Q-02 a Q-05.

## Notas afetadas

[[US-05 - Grão e modelo dimensional]] · [[US-10 - Silver e cadastro de órgãos]] · [[US-11 - Histórico e camada Gold]] · [[Modelo dimensional e linhagem]] · [[Dicionário e mapeamento origem-destino]] · [[Q-02 - Grão, chaves e versão da fato]] · [[Q-03 - Códigos e desempate do cadastro]] · [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]] · [[Matriz de reconciliação]]

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-13 | DE - Jaime | ChatGPT | Proposta inicial e teste de cardinalidade documentado em EV-MOD-01. |
| 2026-12-13 | DE - Jaime | ChatGPT | Atualização da persistência para Delta na Silver e na Gold conforme DEC-DELTA-01. |
| 2026-12-21 | DE - Jaime | ChatGPT | Inclusão do diagrama das sete estruturas da Silver e dos vínculos com o piloto dbt. |
| 2026-12-26 | DE - Jaime | ChatGPT | Alinhamento da chave física da Bronze ao código e da chave proposta da Silver à EV-BR-05. |
