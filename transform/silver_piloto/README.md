# Silver piloto — dbt, DuckDB e SCD2

Prova de conceito da transformação Silver do projeto Conecta BI. A entrada
deste piloto são dois arquivos CSV (instrumentos e unidades gestoras); o
estado de trabalho e os resultados ficam em um banco DuckDB isolado. Não
escreve nas tabelas oficiais do MinIO e não publica a Gold.

O ambiente de referência para execução é o **Linux/Ubuntu do servidor de
desenvolvimento**, conforme a documentação de infraestrutura do projeto.
O piloto foi validado em Windows com os CSVs de estudo; a instalação e a
execução em Linux ainda devem ser verificadas no ambiente de desenvolvimento.

## 1. Arquitetura e limites

| Aspecto | Piloto implementado | Arquitetura oficial prevista |
| --- | --- | --- |
| Entrada | CSVs de teste preservados | Bronze Delta no MinIO |
| Transformação | dbt + DuckDB | dbt + DuckDB |
| Histórico | Snapshot SCD2 em DuckDB persistente | Estado persistente do snapshot e publicação Silver em Delta via delta-rs |
| Orquestração [coordenação das etapas] | Script Python manual | Airflow com controle de lotes e retomada |
| Saída | Views e tabelas DuckDB de desenvolvimento | Entidades Silver Delta e consumo da Gold validada |

A integração com Bronze/MinIO, a publicação Delta e a execução pelo Airflow
não estão implementadas por este subprojeto. Não usar o bucket de produção
nem presumir que a configuração do snapshot escreva diretamente em Delta.
Consultar [DEC-DELTA-01](<../../vault/05 Decisões e evidências/DEC-DELTA-01 - Persistência Delta e publicação da Gold.md>)
e o [guia de infraestrutura](<../../vault/90 Fontes/Originais/infraestrutura_colaborativa_e_dataops.md>).

A decisão DEC-DELTA-01 registra Raw em Parquet imutável e Bronze,
Silver e Gold em Delta Lake. Uma Delta Table é composta por arquivos
Parquet e um log transacional (`_delta_log`); ler indiscriminadamente
os Parquets internos pode incluir arquivos substituídos, gerando dupla
contagem. A leitura deve respeitar a versão da tabela Delta.

As tabelas Silver persistidas previstas são instrumentos, histórico por
versão, unidades gestoras por ano, órgãos por ano, fornecedores e
quarentena por ocorrência. Views intermediárias não exigem raízes
próprias no MinIO. A correspondência entre os modelos do piloto e esses
objetos está em [MODELO_LOGICO.md](MODELO_LOGICO.md). Os prefixos físicos
definitivos e o conector do BI seguem em aberto (Q-06 e Q-07).
Os metadados de origem previstos na Bronze são `_loaded_at`,
`_source_file`, `_batch_id` e `_record_hash`. A integração deverá
confirmar o contrato efetivo com Engenharia no servidor. O alinhamento
foi encerrado no escopo do piloto por DA - Renan em 20/12/2026; não
implementar controle paralelo de lotes. O piloto não comprova que os
metadados da Bronze estejam operacionais nem a rastreabilidade completa.

## 2. Modelos e linhagem

O dbt [ferramenta de transformação e testes] organiza os modelos SQL;
o DuckDB [motor de processamento SQL] executa e armazena os resultados.

| Etapa | Objeto | Responsabilidade |
| --- | --- | --- |
| Entrada | `main_silver.stg_contratos` | Tabela tipada do lote |
| Qualidade | `main_silver.contratos_rejeitados` | View dos identificadores e motivos de rejeição |
| Qualidade | `main_silver.contratos_sem_chave` | View de registros sem ISN |
| Entrada aceita | `main_silver.contratos_para_snapshot` | Uma linha aceita por ISN |
| Cadastro | `main_silver.stg_unidades_gestoras` | Tabela tipada do cadastro |
| Qualidade cadastral | `main_silver.unidades_gestoras_rejeitadas` | View de rejeições do cadastro |
| Cadastro anual | `main_silver.unidades_gestoras_ano` | Uma linha por ano e código da gestora |
| Cadastro anual | `main_silver.orgaos_ano` | Uma linha por ano e código do órgão |
| Histórico | `main_silver_historico.snap_contratos` | Uma linha por versão observada |
| Posição corrente | `main_silver.contratos_correntes` | Uma versão aberta por ISN |
| Enriquecimento | `main_silver.contratos_associados` | Posição corrente associada aos cadastros anuais |

O prefixo `main_` resulta da configuração de schemas [agrupamentos
lógicos de objetos no banco] do perfil de desenvolvimento.
As associações de órgão e gestora são independentes, por código textual
e ano da assinatura. O LEFT JOIN [junção que preserva as linhas da
esquerda] mantém instrumentos sem correspondência; não substitui o órgão
informado pelo órgão da gestora. Instrumentos válidos sem correspondência
são órfãos de órgão, identificados por `orgao_encontrado = false`. Não são
rejeitados por essa condição; preservam chave e valor. Na futura Gold,
receberão `sk_orgao = -1` (Órgão Não Encontrado), conforme IND-06.

O modelo completo, incluindo granularidade [o que cada linha representa],
chaves, relacionamentos e lacunas, está em [MODELO_LOGICO.md](MODELO_LOGICO.md).

Os modelos correntes preservam todos os tipos de instrumento aceitos.
A seleção de elegíveis para a Gold ocorre depois da seleção da versão;
a população de contratação não corresponde automaticamente ao total da Silver.
Para o piloto, DA - Renan definiu em 20/12/2026 a inclusão de CONTRATO,
CONTRATO DE RATEIO e CONTRATO.SUBVENCAO. As duas categorias de despesa sem
contrato permanecem na Silver, mas fora desse recorte analítico. A seleção
foi conferida em SQL, sem implementação da Gold ou aprovação coletiva
registrada para produção. O mapeamento dos seis indicadores para o PBIP
do PR #21 está em [MODELO_LOGICO.md, seção 7.1](MODELO_LOGICO.md#71-mapeamento-dos-indicadores-para-o-pbip-integrado).

## 3. Executar o piloto em Linux/Ubuntu

### Pré-requisitos

- Repositório já clonado no ambiente de desenvolvimento individual.
- Python 3 com suporte a `venv` e `pip`. O ambiente validado localmente
  usou Python 3.13.5; conferir a compatibilidade das versões no servidor.
- Dois CSVs de teste autorizados, legíveis e fora do Git.
- Espaço para o banco de trabalho e acesso de instalação às dependências.
  Caso falte algum requisito do sistema, solicitar suporte à Engenharia.

Não é necessário acesso ao MinIO ou ao Airflow para o ensaio CSV.
Não usar ambiente de produção para testes manuais.

### Preparar ambiente isolado

A partir da raiz do repositório, no terminal Bash [shell do Linux]:

```bash
cd transform/silver_piloto

python3 --version
python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements-piloto.txt
python -m pip check
dbt --version
```

O ambiente virtual [diretório com Python e dependências isolados] é criado
em cada ambiente e não acompanha o Git. O arquivo de requisitos define
as versões observadas no teste local, não uma atualização automática.
A criação acima não depende de uma pasta .venv preexistente.

### Configurar as entradas e o banco

Ainda em `transform/silver_piloto/`, substitua os dois caminhos de exemplo
pelos caminhos dos arquivos de teste acessíveis ao seu usuário Linux.
Escolha um banco de desenvolvimento próprio, separado do estado oficial.

```bash
export DBT_CONTRATOS_CSV="/caminho/para/contratos.csv"
export DBT_GESTORAS_CSV="/caminho/para/unidades_gestoras.csv"
export DBT_DUCKDB_PATH="$PWD/silver_piloto_validacao.duckdb"

python -c 'import os; from pathlib import Path; assert all(Path(os.environ[k]).is_file() for k in ("DBT_CONTRATOS_CSV", "DBT_GESTORAS_CSV")), "Confira os caminhos dos CSVs"'
```

As variáveis de ambiente [configurações fornecidas ao processo] permitem
usar caminhos distintos sem alterar código. O banco escolhido deve
persistir entre execuções se o objetivo for acompanhar versões SCD2.
Não apagar nem substituir o estado de um histórico que se deseja preservar.
Não versionar CSVs, bancos, logs, target ou .venv; não publicar dados pessoais.

O piloto aceita instrumentos separados por ponto e vírgula e gestoras
separadas por vírgula, com os cabeçalhos usados nos modelos de staging.

### Executar e validar

```bash
python scripts/executar_piloto.py
```

Esse script executa, em sequência:

1. `dbt build --select path:models/silver --profiles-dir .`: entrada,
   cadastros e testes de qualidade antes do histórico.
2. `dbt snapshot --select snap_contratos --profiles-dir .`: processamento SCD2.
3. `dbt test --select snap_contratos --profiles-dir .`: testes do histórico.
4. `dbt build --select path:models/consumo --profiles-dir .`: posição corrente,
   associações e testes de reconciliação.

Se uma etapa falhar, o script encerra. Não executar snapshot isoladamente
depois de falhas de qualidade. Processar um lote por vez e fechar outras
conexões que escrevam no mesmo DuckDB. Processar lotes em ordem observada;
não usar reprocessamento antigo isolado para substituir o estado mais recente.

Com os modelos atuais, espera-se a execução de 10 modelos, 19 testes
e 1 snapshot; conferir os resultados, e não apenas a mensagem final
do script.

### Consultar a saída

A consulta abaixo abre o banco em modo somente leitura:

```bash
python -c 'import os, duckdb; c=duckdb.connect(os.environ["DBT_DUCKDB_PATH"], read_only=True); c.sql("select count(*) as instrumentos, sum(valor_contrato) as valor_total, count(*) filter (where gestora_encontrada) as com_gestora, count(*) filter (where orgao_encontrado) as com_orgao from main_silver.contratos_associados").show()'
```

As consultas adicionais estão em
[consultas_aprendizado.sql](consultas_aprendizado.sql). Nunca publicar
CPFs/CNPJs brutos, nomes pessoais ou registros completos em logs ou evidências.

### Ensaio sintético e verificações de código

```bash
python scripts/verificar_scd2.py
```

O ensaio cria CSVs e banco fictícios temporários em `target/`. Verifica
carga inicial, repetição, mudanças de negócio e metadados, datas
sentinela, ausência parcial, duplicatas, bloqueios de qualidade, associação anual em dois exercícios e
preservação do órfão sem alterar o banco escolhido no passo anterior.

Para verificar os dois apontamentos Ruff da revisão do PR #22:

```bash
python -m pip install ruff==0.17.8
python -m ruff check scripts/verificar_scd2.py --select I001,PLW1510
```

Ruff [verificador estático de código Python] é uma ferramenta de
desenvolvimento, não uma dependência de execução do pipeline. A versão
acima foi usada na validação local.

Ao encerrar a sessão de trabalho, use `deactivate` para sair do ambiente
virtual; em outro terminal será necessário ativá-lo novamente e configurar
as variáveis de ambiente.

## 4. Regras de qualidade e SCD2

- ISN e códigos ficam como texto, preservando zeros iniciais. Formatos
  divergentes de órgão/gestora em instrumentos são sinalizados, sem
  completar códigos por suposição.
- Valor contratado é DECIMAL(18,2), sem arredondamento silencioso, sem
  imputação de zero; não representa valor pago.
- Datas opcionais com ano 0001 viram NULL [ausência de valor] com alerta;
  assinatura obrigatória sentinela e datas opcionais impossíveis preenchidas
  provocam rejeição.
- ISN, assinatura ou valor inválido, ISN repetido e conflitos cadastrais
  bloqueiam o fluxo antes do snapshot. Duplicatas cadastrais idênticas
  são consolidadas.
- O snapshot usa `unique_key: isn_sic`, `strategy: check` e os 17
  atributos de negócio de `snapshots/snap_contratos.yml`. Alterações
  apenas técnicas não abrem nova versão.
- `dbt_scd_id` identifica a versão; `dbt_valid_from` e
  `dbt_valid_to` definem o intervalo técnico [início, fim), em UTC.
  Fim nulo indica versão aberta. A validade SCD2 não é a vigência contratual.
- Para o corte técnico T, selecionar início <= T e (fim nulo ou T < fim).
  `hard_deletes: ignore` mantém instrumentos ausentes em lotes parciais.
- Repetir dados de negócio idênticos não deve abrir outra versão.
  O histórico não recupera mudanças ocorridas entre capturas não realizadas.
- As associações são verificadas quanto a chaves únicas, campos obrigatórios
  e reconciliação dos pares (ISN, valor). Não rejeitar instrumentos apenas
  por ausência de órgão, nem confundir a cobertura com a população Gold.

Exemplo fictício:

| ISN | Valor | Início observado | Fim observado | Corrente |
| --- | ---: | --- | --- | --- |
| 000123 | 100,00 | 15/12 10h | 15/12 11h | Não |
| 000123 | 120,00 | 15/12 11h | NULL | Sim |

A alteração de transformações ou colunas monitoradas pode exigir migração
controlada do estado anterior; não assumir que qualquer banco legado
possa ser reutilizado sem avaliação.

## 5. Evidências e próximos passos

Na validação local em 20/12/2026, 19 testes dbt, 10 modelos e 1 snapshot
foram executados com sucesso; o ensaio sintético e as duas regras Ruff
da revisão também passaram. No recorte CSV: 2.750 instrumentos correntes,
R$ 745.880.773,83 de valor contratado de todos os tipos, 2.750 versões
abertas, 5.023 chaves anuais de gestora, 670 chaves anuais de órgão,
2.750 gestoras encontradas e 1.609 órgãos encontrados. Não houve
multiplicação dos instrumentos ou valores durante a associação.
Esses números são evidências do recorte, não valores fixos de aceitação
para outros lotes nem valores da futura fato elegível. Na seleção dos
três tipos elegíveis, a consulta retornou 2.718 instrumentos,
R$ 744.909.697,99 e 1.140 órfãos de órgão (R$ 78.007.149,34),
sem perda desses valores no agrupamento.

Permanecem pendentes:

- Verificar no servidor os metadados da Bronze, a rastreabilidade de
  observações/lotes e a integração; não implementar controle duplicado.
- Semântica dos códigos e rótulos oficiais dos órgãos (Q-03), identidade
  de fornecedores e validação coletiva da população elegível da Gold.
- Validação entre lotes reais e execução em Linux; o cenário sintético
  com dois exercícios e órgão órfão passou localmente.
- Leitura Bronze Delta, persistência Silver via delta-rs, retomada após
  falha e orquestração Airflow no ambiente autorizado.
- Publicação e reconciliação da Gold; instrumentos elegíveis sem órgão
  deverão ser preservados com `sk_orgao = -1` conforme o desenho oficial.

Referências: DEC-MOD-01, DEC-DELTA-01, Q-03, US-10 e US-11 no vault;
[modelo lógico](MODELO_LOGICO.md). Referências técnicas complementares:
[dbt snapshots](https://docs.getdbt.com/docs/build/snapshots) e
[conversões DuckDB](https://duckdb.org/docs/stable/sql/expressions/cast).
