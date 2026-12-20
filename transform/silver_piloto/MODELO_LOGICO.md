# Modelo lógico da Silver piloto

**Estado:** proposta de documentação do piloto implementado e validado localmente.
**Responsável:** DA - Renan | **Data:** 2026-12-20 | **Apoio IA:** ChatGPT.

## 1. Escopo

O piloto lê dois CSVs e transforma os dados com dbt/DuckDB. A Silver
oficial deverá ler a Bronze Delta no MinIO e persistir os objetos previstos
em Delta Lake. Este desenho descreve o código existente, não uma publicação
no servidor nem a implementação da Gold.

Granularidade [o que uma linha representa], chave de negócio [identificador
da entidade na origem] e cardinalidade [quantidade de correspondências entre
entidades] são as regras centrais da modelagem.

## 2. Linhagem [caminho percorrido pelos dados]

```mermaid
flowchart LR
    CSV1["CSV instrumentos"] --> SC["stg_contratos"]
    SC --> CP["contratos_para_snapshot"]
    SC --> CR["contratos_rejeitados"]
    SC --> CK["contratos_sem_chave"]
    CP --> H["snap_contratos (SCD2)"]
    H --> C["contratos_correntes"]
    CSV2["CSV gestoras"] --> SG["stg_unidades_gestoras"]
    SG --> UR["unidades_gestoras_rejeitadas"]
    SG --> UG["unidades_gestoras_ano"]
    UG --> O["orgaos_ano"]
    C --> A["contratos_associados"]
    UG --> A
    O --> A
    A -.-> G["Gold futura: população elegível"]
```

As rejeições são inspecionadas por testes antes do snapshot; o fluxo é
executado por `scripts/executar_piloto.py`.

## 3. Grão, chaves e materialização

| Objeto | Grão | Identificação ou chave lógica | Materialização |
|---|---|---|---|
| stg_contratos | Registro de entrada do lote | ISN candidato; id_origem para rastreio | Tabela |
| contratos_para_snapshot | Instrumento aceito | isn_sic único e não nulo | View |
| contratos_rejeitados | Registro rejeitado do lote | id_origem, isn_sic e motivo; não é PK garantida | View |
| contratos_sem_chave | Registro sem ISN | id_origem, quando disponível | View |
| stg_unidades_gestoras | Registro cadastral do lote | id_origem; ano e codigo candidatos | Tabela |
| unidades_gestoras_rejeitadas | Registro cadastral rejeitado | id_origem, ano, codigo e motivo | View |
| unidades_gestoras_ano | Unidade gestora por exercício | (ano, codigo) | View |
| orgaos_ano | Código de órgão por exercício | (ano, cod_orgao) | View |
| snap_contratos | Versão observada de um instrumento | dbt_scd_id; isn_sic identifica o instrumento | Tabela de snapshot |
| contratos_correntes | Última versão observada por instrumento | isn_sic | View |
| contratos_associados | Instrumento corrente com cadastro anual | isn_sic | View |

View [consulta armazenada], PK [chave primária] e FK [chave estrangeira].
As chaves acima são regras lógicas verificadas por testes dbt; não são
declarações de PK/FK físicas em todas as relações DuckDB. As visões de
rejeição são do lote atual, não uma quarentena persistente por lote.

## 4. Relacionamentos das entidades

```mermaid
erDiagram
    CONTRATOS_PARA_SNAPSHOT o|--o| CONTRATOS_CORRENTES : "entrada aceita (lote atual)"
    CONTRATOS_CORRENTES ||--|| CONTRATOS_ASSOCIADOS : "mesmo ISN"
    UNIDADES_GESTORAS_ANO o|--o{ CONTRATOS_ASSOCIADOS : "ano de assinatura + codigo"
    ORGAOS_ANO o|--o{ CONTRATOS_ASSOCIADOS : "ano de assinatura + cod_orgao"
    SNAP_CONTRATOS ||--o| CONTRATOS_CORRENTES : "versao aberta"
    UNIDADES_GESTORAS_ANO }o--o| ORGAOS_ANO : "ano + codigoorgao (projecao)"
    SNAP_CONTRATOS {
        varchar dbt_scd_id PK
        varchar isn_sic
        timestamp dbt_valid_from
        timestamp dbt_valid_to
        timestamp dbt_updated_at
    }
    CONTRATOS_CORRENTES {
        varchar isn_sic PK
        varchar cod_gestora
        varchar cod_orgao
        date data_assinatura
        decimal valor_contrato
    }
    CONTRATOS_ASSOCIADOS {
        varchar isn_sic PK
        integer ano_referencia
        varchar gestora_cadastro
        varchar orgao_cadastro
        boolean gestora_encontrada
        boolean orgao_encontrado
    }
    UNIDADES_GESTORAS_ANO {
        integer ano PK
        varchar codigo PK
        varchar codigoorgao
        varchar titulo
    }
    ORGAOS_ANO {
        integer ano PK
        varchar cod_orgao PK
    }
    CONTRATOS_PARA_SNAPSHOT {
        varchar isn_sic PK
    }
```

O diagrama representa cardinalidades lógicas, não DDL. A relação com a
entrada atual é opcional do ponto de vista do histórico: um instrumento
ausente em lote parcial pode permanecer corrente. Cada instrumento
corrente pode encontrar zero ou uma gestora e zero ou um órgão por ano;
vários instrumentos podem apontar para o mesmo cadastro. Os vínculos são
independentes. O órgão de origem não é substituído pelo órgão da gestora.

A referência anual é YEAR(data_assinatura), aprovada segundo relato de
Renan em 20/12/2026. A equivalência semântica dos códigos e os nomes
oficiais de órgãos ainda requerem validação (Q-03).

## 5. Histórico SCD2 [preserva versões observadas]

- Chave de negócio: isn_sic textual.
- Estratégia check, com os 17 atributos em snapshots/snap_contratos.yml.
- Mudança de negócio normalizada abre uma versão; mudanças apenas
  técnicas e repetição não abrem versões.
- hard_deletes: ignore; ausência em lote parcial não encerra a versão.
- dbt_valid_from e dbt_valid_to são limites técnicos de observação;
  data_assinatura, data_inicio, data_termino e data_rescisao são datas de
  negócio, não os limites SCD2.
- Intervalo lógico: [dbt_valid_from, dbt_valid_to), com final nulo para
  versão aberta. O teste rejeita sobreposição, não exige continuidade
  entre intervalos.
- O snapshot conserva os metadados que abriram a versão; não é um
  registro completo de todas as observações ou lotes.

## 6. Qualidade e evidência do piloto (20/12/2026)

- 10 modelos, 19 testes dbt e 1 snapshot executados sem erros ou avisos
  no fluxo integrado; os seis novos testes de associações passaram.
- 2.750 ISNs correntes, 2.750 versões abertas, nenhuma encerrada no
  recorte real, e R$ 745.880.773,83 de valor contratado (todos os tipos).
- 670 pares anuais únicos de órgão, nenhum nulo; 2.750 instrumentos com
  gestora encontrada e 1.609 com órgão encontrado (58,51%); 1.141 sem
  correspondência de órgão no recorte, sem perda financeira na junção.
- Comparação (ISN, valor) antes/depois sem diferenças; ensaio sintético
  de alterações, repetição, datas sentinela, rejeição e ausência parcial
  aprovado novamente.
- O ensaio sintético final passou com o mesmo código de gestora em 2025
  e 2026, com títulos e órgãos distintos: a assinatura selecionou 2026
  sem multiplicação. Um instrumento órfão permaneceu com seu valor e
  código de origem; falta validar o comportamento entre lotes reais.

## 7. Mapeamento para a Gold (proposta, não implementada neste piloto)

| Destino | Origem lógica | Regra e lacuna |
|---|---|---|
| fct_contratos | contratos_associados | Uma versão elegível por ISN no corte; ainda falta seleção de elegíveis, mapas SK e publicação |
| dim_orgaos | orgaos_ano | SK estável por ano e código; rótulo oficial pendente; órfãos elegíveis recebem SK -1 na Gold |
| dim_fornecedores | Atributos de fornecedor dos instrumentos | Consolidar identidade válida e nome autorizado; documento bruto restrito |
| dim_tempo | Datas de negócio | Calendário contínuo com chaves para assinatura e vigência |

A proposta original DEC-MOD-01 inclui CONTRATO e CONTRATO DE RATEIO.
Em 20/12/2026, DA - Renan orientou incluir CONTRATO.SUBVENCAO na
população elegível do piloto. A seleção é para consumo analítico, não
para rejeição na Silver; a confirmação coletiva da regra de produção
ainda não foi registrada. A consulta somente leitura do recorte retornou
2.718 instrumentos distintos, R$ 744.909.697,99 e 1.140 órfãos de órgão
(R$ 78.007.149,34). As duas categorias de despesa sem contrato ficam
fora dessa população, mas permanecem na Silver.

### 7.1. Mapeamento dos indicadores para o PBIP integrado

Fontes: catálogo IND-01 a IND-06 (Caso, p. 4), PR #19 (Gold sintética)
e PR #21 (FAlisson, incorporado em 17/12/2026). Conferidos os arquivos
TMDL da main remota: fContratos, dOrgao, dFornecedor, dTempo e _medidas.
A fonte Silver é main_silver.contratos_associados, com uma versão
corrente por ISN. Não se alterou o PBIP, nem se implementou a Gold.

| Indicador | Campos Silver | Gold sintética / PBIP | Lacuna ou resultado |
|---|---|---|---|
| IND-01 Total contratado | valor_contrato, isn_sic, data_assinatura, descricao_tipo | valor_contratado / fContratos[Valor do Contratos]; Valor Geral Contrato (SUM) | R$ 744.909.697,99; manter decimal e não apresentar como pagamento |
| IND-02 Concentração por órgão | orgao_cadastro, ano_referencia, orgao_encontrado, valor_contrato | sk_orgao / fContratos[ID - Orgão] ↔ dOrgao[ID - orgao]; Nome do Orgão | 64 grupos incluindo órfãos; soma reconciliada. Nome oficial e SK pendentes; nome da gestora não substitui órgão |
| IND-03 Fornecedor por quantidade e valor | documento_fornecedor, nome_credor, isn_sic, valor_contrato | sk_fornecedor / fContratos[ID - fornecedor] ↔ dFornecedor[ID - fornecedor]; Fornecedor | 864 documentos distintos, nenhum documento ou nome vazio; 4 documentos com mais de um nome distinto. Identidade, nome canônico, privacidade e SK pendentes |
| IND-04 Evolução temporal | data_assinatura, isn_sic, valor_contrato | data_assinatura / fContratos[Data Assinatura] ↔ dTempo[data] | 03 a 30/11/2026, um único mês: validar vários meses no servidor; confirmar Q-04 |
| IND-05 Vencimento | data_termino, data_rescisao, descricao_situacao, isn_sic | data_fim_vigencia / fContratos[data_fim-vigencia]; Dias para Vencimento, Status da Vigência | Nenhuma data de término vazia no recorte; referência fixa 11/01/2027 no PBIP; regra temporal e elegibilidade por situação/rescisão ainda requerem confirmação (Q-05) |
| IND-06 Órfãos | orgao_encontrado, orgao_cadastro, isn_sic | sk_orgao = -1, dOrgao[Nome do Orgão] = Órgão Não Encontrado; Contratos Sem Órgão | 1.140 elegíveis sem órgão; preservar valores e código original, sinalizar na Silver e mapear sentinela na Gold |

A dimensão tempo deve ser construída pela Gold, assim como as SKs
estáveis (contrato, órgão, fornecedor e calendário). O documento
bruto do fornecedor permanece restrito na Silver; a Gold deve usar
identidade e rótulo autorizados. A Gold sintética tem quatro seeds,
não é a Gold real. O PR #21 consome CSV através de caminhos locais,
possui conversões numéricas de código antes de conversão para texto
e remove as duas últimas linhas da dimensão fornecedor. Na migração,
rever essas etapas para preservar zeros e não excluir fornecedores;
a formatação monetária via FORMAT devolve texto, portanto manter
medidas numéricas para ordenação e agregação.

Ensaio somente leitura em 20/12/2026: agrupamentos por documento e
por órgão (incluindo sentinela textual ilustrativo -1) reconciliaram
2.718 e R$ 744.909.697,99. Simulação da referência e faixas do PBIP
(11/01/2027, sem filtro adicional de situação): 2.212 vencidos,
3 críticos (0–7 dias), 1 atenção (8–15), 10 acompanhamento (16–30),
492 fora da faixa. Isso demonstra disponibilidade de campos e não
aprova a regra temporal, nem prova conciliação com Power BI real.

## 8. Evolução para o servidor

Pendentes: metadados por lote e quarentena persistente; prova entre
lotes reais em ordem de observação; integração Bronze/Delta no MinIO;
identidade de fornecedores; nomes oficiais e semântica de órgãos;
validação coletiva da elegibilidade proposta; mapas SK persistentes; publicação e
reconciliação da Gold. O piloto usa CSV e DuckDB local, sem escrita Delta.

Referências: DEC-MOD-01, DEC-DELTA-01, Q-03, US-10, US-11,
EV-MOD-02, SESS-SILVER-PILOTO-02 no vault; código de models/, snapshots/,
tests/ e scripts/ deste diretório. As escolhas de produção não são
aprovadas por este documento.

### Decisão de escopo do piloto (Renan, 20/12/2026)

Por ora, não implementar um controle de lotes paralelo no script Python.
A arquitetura documenta `_loaded_at`, `_source_file`, `_batch_id` e
`_record_hash` na Bronze. Alinhamento encerrado no escopo do piloto por Renan em 20/12/2026; verificar no servidor o que já está
implementado, o contrato dos metadados, a forma de leitura e o
acompanhamento das execuções antes de definir a integração Silver.
O piloto CSV não comprova a rastreabilidade completa; os metadados
técnicos do snapshot não substituem os metadados de ingestão.
### Mapeamento de persistência previsto (DEC-DELTA-01)

A escolha de 13/12/2026 orienta Parquet imutável na Raw e tabelas
Delta na Bronze, Silver e Gold. A nota está em estado proposto e a
integração no servidor ainda exige prova de conceito.

| Objeto previsto na Silver Delta | Modelo relacionado no piloto | Observação |
| --- | --- | --- |
| instrumentos | contratos_para_snapshot / posição observada | Confirmar a fonte de estado persistido e aplicar MERGE por ISN |
| instrumentos_hist | snap_contratos | Publicar versões e intervalos via delta-rs; manter estado DuckDB recuperável |
| unidades_gestoras_ano | unidades_gestoras_ano | Persistir por (ano, codigo) |
| orgaos_ano | orgaos_ano | Persistir por (ano, cod_orgao); falta definir rótulos e atributos completos |
| fornecedores | atributos dos instrumentos | Entidade própria ainda não implementada; validar identidade e privacidade |
| quarentena | contratos_rejeitados / unidades_gestoras_rejeitadas | Persistência por ocorrência/lote ainda não implementada |
| contratos_elegiveis (view) | contratos_correntes / contratos_associados | Selecionar versão no corte, população e vínculos; seleção validada em consulta local, não implementada na Gold |

Staging e demais views auxiliares não requerem diretórios Delta próprios.
A tabela Delta usa Parquets e log transacional; ler apenas os arquivos
ativos segundo o log, sem glob de todos os Parquets. O formato físico
não muda as chaves nem a granularidade lógica. Q-06 e Q-07 permanecem
abertas quanto a prefixos e consumo de BI. Não foi implementada escrita
Delta; nenhuma raiz real no MinIO é definida neste documento.
## 9. Diagrama editável no DbSchema

O arquivo [modelo_silver_piloto.dbs](modelo_silver_piloto.dbs) é um
projeto offline independente, no mesmo dialeto de modelagem PostgreSQL
do comparativo de DWs. Representa os tipos equivalentes do DuckDB e
contém apenas o esquema, sem registros nem credenciais. As views são
representadas como caixas de entidades para fins de modelagem.
Os relacionamentos são lógicos, e as PKs representam a granularidade
testada, não uma alteração física. Não sincronizar nem aplicar DDL a um
banco real a partir desse arquivo.

Diagramas: 01 - Silver lógica e relacionamentos; 02 - Entrada e qualidade;
03 - Inventário completo da Silver. Cores: azul = consumo, roxo =
histórico, verde = cadastro anual, laranja = entrada, vermelho =
qualidade/rejeições. O arquivo foi conferido estruturalmente contra
information_schema do DuckDB (11 objetos, 184 colunas, cinco relações
lógicas); a visualização foi aberta no DbSchema Community por meio de uma réplica SQLite vazia em target/modelo_silver_visual.sqlite; o arquivo offline .dbs exige recursos Pro. A réplica é somente visual e não integra o pipeline.
A linhagem de transformação está no diagrama Mermaid da seção 2,
não é representada por FKs artificiais no DbSchema.
