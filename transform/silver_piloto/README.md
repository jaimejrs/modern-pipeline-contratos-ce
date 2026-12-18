# Silver piloto: CSV, dbt, DuckDB e SCD2

Este piloto continua o primeiro exercicio local de Renan. A entrada sao os dois CSVs ja existentes. O resultado fica em **silver_piloto_v2.duckdb**, um novo arquivo DuckDB [banco de dados local que executa SQL]. O projeto anterior, seu banco e a Gold existente permanecem no local original.

Esta continuacao fica em `transform/silver_piloto/`, a partir da raiz do repositorio.

## Entenda o que acontece

O dbt [ferramenta que organiza e executa transformacoes SQL e suas verificacoes] executa modelos [consultas SQL salvas em arquivos]. DuckDB processa essas consultas e guarda as tabelas.

| Etapa | Objeto criado | O que significa |
| --- | --- | --- |
| Ler e tipar contratos | `main_silver.stg_contratos` | Staging [preparacao da entrada]. Uma tabela guarda os campos selecionados do CSV para esta execucao. |
| Identificar rejeicoes | `main_silver.contratos_rejeitados` | Quarentena [identificadores e motivos de registros que precisam de tratamento]. |
| Preparar historico | `main_silver.contratos_para_snapshot` | Consulta com registros aceitos. Os testes verificam chave unica e qualidade antes de avancar. |
| Guardar versoes | `main_silver_historico.snap_contratos` | Snapshot SCD2 [tabela que encerra a versao anterior e guarda uma nova quando atributos acompanhados mudam]. |
| Consultar ultima versao | `main_silver.contratos_correntes` | View [consulta salva] que seleciona apenas versoes com fim aberto. |
| Preparar cadastro | `main_silver.unidades_gestoras_ano` | Uma linha por ano e codigo da gestora; duplicatas identicas sao consolidadas. |

Os schemas [agrupamentos de tabelas no banco] recebem o prefixo `main_` da configuracao de desenvolvimento do dbt.

O nome `contratos_correntes` foi mantido para facilitar a continuidade. Essa consulta inclui **todos os tipos de instrumento** observados, inclusive despesas. A regra de elegibilidade [quais tipos entram nas medidas contratuais] sera aplicada depois de escolher uma versao por ISN. O total de instrumentos nao equivale ao total de contratos elegiveis.

## O que abre uma versao SCD2

A chave de negocio [identificador que reconhece o mesmo instrumento entre cargas] e `isn_sic`, preservada como texto. A lista `check_cols` [campos comparados para detectar mudancas] fica em `snapshots/snap_contratos.yml`.

A comparacao acompanha numero, codigos, identidade e nome do fornecedor, tipo, situacao, modalidade, objeto, datas contratuais e valor. ID tecnico e `updated_at` [data de atualizacao informada pela origem] ficam fora da comparacao. Uma mudanca apenas nesses metadados [informacoes sobre o registro] nao abre versao. Os metadados armazenados no snapshot continuam ligados a observacao que abriu aquela versao; nao representam necessariamente a ultima leitura do CSV.

Exemplo **ficticio**:

| ISN | Valor | Inicio da observacao | Fim da observacao | Corrente? |
| --- | ---: | --- | --- | --- |
| 000123 | 100,00 | 15/12 as 10h | 15/12 as 11h | Nao |
| 000123 | 120,00 | 15/12 as 11h | NULL [sem fim registrado] | Sim |

- `dbt_scd_id`: identificador de cada versao.
- `dbt_valid_from`: instante em que o dbt abriu a versao.
- `dbt_valid_to`: instante de encerramento; NULL indica versao corrente.

Esses instantes tecnicos usam UTC [referencia mundial de horario] pela configuracao do banco. Sao observacoes do processamento, diferentes de assinatura e vigencia contratual. Uma captura feita hoje de um contrato antigo inicia o historico observado hoje. A estrategia `check` [comparacao dos valores escolhidos] nao recupera mudancas que ocorreram entre duas capturas.

Para consultar uma posicao conhecida no instante T, usar inicio <= T e (fim ausente ou T < fim). O limite final e exclusivo [a versao antiga deixa de valer exatamente quando a nova comeca].

Uma entrada identica nao cria outra versao: isso e idempotencia [repetir a mesma operacao preserva o resultado]. A ausencia de um instrumento em um CSV parcial nao comprova exclusao; `hard_deletes: ignore` preserva sua versao corrente.

## Regras de tratamento deste piloto

- Codigos, documentos e ISN permanecem texto, com zeros iniciais. Nao completar ou truncar codigos por suposicao. O formato de orgao/gestora recebe alerta quando diverge de oito/seis digitos; ausencia de orgao nao elimina o instrumento.
- Campos vazios recebem NULL [ausencia de valor]. Numero de contrato e datas opcionais podem estar ausentes.
- Valor contratado usa DECIMAL(18,2) [numero exato com ate 18 digitos, sendo dois decimais]. Neste CSV, o formato aceito usa ponto decimal e ate duas casas. Formatos diferentes ou excesso de casas bloqueiam o historico para evitar arredondamento silencioso. Nao substituir falha por zero.
- Datas opcionais com ano 0001 viram ausencia sinalizada em `alerta_data_sentinela`. Outras datas opcionais preenchidas e impossiveis de converter geram rejeicao.
- ISN ausente, assinatura ausente/invalida ou valor invalido geram rejeicao. A consulta registra o primeiro motivo impeditivo; uma nova execucao pode revelar outro depois da correcao.
- Qualquer rejeicao bloqueia o fluxo antes do snapshot. ISN repetido tambem bloqueia, inclusive se as linhas forem iguais. Investigar o conflito antes de escolher uma linha.
- No cadastro, duplicatas com os mesmos atributos de negocio viram uma linha. Atributos divergentes para (ano,codigo) bloqueiam o fluxo. O piloto exige ano de quatro digitos, entre 1900 e 9999.
- As tabelas de staging [entrada preparada] congelam a leitura ate a proxima execucao. Os CSVs originais devem ser preservados.
- Documentos e nomes de fornecedores ficam apenas no banco local restrito. Os exemplos e consultas de aprendizado usam agregados [resumos] e dados ficticios.

## Executar no PowerShell

Para aproveitar o ambiente virtual [pasta com Python e pacotes isolados] em `transform/.venv`, execute a partir da raiz do repositorio. Substitua os caminhos de exemplo pelos caminhos dos seus CSVs locais:

```powershell
Set-Location 'transform/silver_piloto'
$pythonPiloto = (Resolve-Path '../.venv/Scripts/python.exe').Path

$env:DBT_CONTRATOS_CSV = 'C:/dados/contratos_novembro_2026.csv'
$env:DBT_GESTORAS_CSV = 'C:/dados/unidade_gestora_202612050722.csv'
$env:DBT_DUCKDB_PATH = (Join-Path (Get-Location) 'silver_piloto_v2.duckdb')
& $pythonPiloto scripts/executar_piloto.py
```

O script executa, em sequencia:

1. `dbt build --select path:models/silver --profiles-dir .`: cria a entrada e executa suas verificacoes.
2. `dbt snapshot --select snap_contratos --profiles-dir .`: abre/encerra versoes.
3. `dbt test --select snap_contratos --profiles-dir .`: verifica identificadores de versao e intervalos.
4. `dbt build --select path:models/consumo --profiles-dir .`: cria a consulta corrente e verifica uma linha por ISN.

Se uma etapa falhar, o script encerra. Nao executar snapshot isoladamente depois de um erro na entrada: o comando sozinho nao verifica a qualidade. Fechar outras conexoes de escrita ao DuckDB e executar um lote de cada vez.

Se ainda nao existir o ambiente virtual, execute os comandos abaixo a partir de `transform/silver_piloto/`. Depois configure as variaveis de ambiente e execute o script conforme acima.

```powershell
python -m venv ../.venv
$pythonPiloto = (Resolve-Path '../.venv/Scripts/python.exe').Path
& $pythonPiloto -m pip install -r requirements-piloto.txt
```

O pip [instalador de pacotes Python] usa as versoes do ambiente observado, nao uma recomendacao de atualizacao.

## Consultar o resultado

Depois de executar o piloto, esta consulta retorna apenas resumos:

```powershell
& $pythonPiloto -c "import duckdb; c=duckdb.connect('silver_piloto_v2.duckdb',read_only=True); print(c.sql('select count(*) as instrumentos, sum(valor_contrato) as valor_instrumentos from main_silver.contratos_correntes').fetchall())"
```

Abra `consultas_aprendizado.sql` para seguir seis consultas explicadas. Se usar um editor SQL, conecte ao banco DuckDB desta pasta.

Para estudar os arquivos, leia primeiro `models/silver/stg_contratos.sql`, depois `contratos_para_snapshot.sql`, depois `snapshots/snap_contratos.yml` e por ultimo `models/consumo/contratos_correntes.sql`.

`ref('nome')` [referencia a outro modelo do dbt] informa qual objeto usar e sua dependencia [qual etapa precisa existir antes]. `trim` remove espacos das pontas; `nullif` transforma o texto vazio em ausencia; `try_cast` tenta converter o tipo e devolve NULL se falhar. As regras de rejeicao tornam essas falhas visiveis.

## Conferir a SCD2 com dados ficticios

```powershell
& $pythonPiloto scripts/verificar_scd2.py
```

O ensaio cria CSVs e banco temporarios em `target/`, sem alterar o banco do piloto nem os CSVs originais. Confere carga inicial, repeticao, mudanca so de metadados, alteracao de valor/situacao, ausencia parcial, zeros, datas, duplicatas identicas e bloqueio de entradas invalidas/conflitos.

## Resultado desta continuacao

Na execucao local de 15/12/2026, a entrada, o historico corrente e a consulta corrente mantiveram **2.750 instrumentos** e **R$ 745.880.773,83**, considerando todos os tipos. O cadastro ficou com **5.023 pares anuais**. Nao houve rejeicoes ou alertas de formato/data sentinela nesse lote. As 13 verificacoes dbt passaram.

Esses resultados comprovam o recorte do CSV e o banco local. O ensaio sintetico complementa o teste de mudancas; nao comprova alteracoes reais entre capturas da API.

## Proxima parte da Silver

A associacao anual [ligacao entre instrumento e cadastro pelo periodo correto] depende da regra de ano e das divergencias ja registradas em Q-03. O desenho DEC-MOD-01 propoe associacoes independentes de orgao e gestora. Esta continuacao prepara o cadastro anual e o historico antes dessa associacao.

Tambem ficam para etapas seguintes a identidade validada de fornecedores, o enriquecimento [acrescimo dos atributos cadastrais], a selecao de instrumentos elegiveis e a integracao com a Gold existente. O historico contratual e criado antes do enriquecimento, para que uma correcao de nome no cadastro nao pareca uma mudanca no contrato.

Na arquitetura final, a entrada sera substituida pela Bronze no MinIO [armazenamento de objetos]. A publicacao Silver em Delta Lake [formato de tabelas com registro transacional] e sua retomada dependem dos ensaios de DEC-DELTA-01. O arquivo DuckDB deste piloto e um estado de trabalho local.

A lista de campos comparados mudou em relacao ao exercicio anterior. Por isso, este piloto usa banco novo. Reutilizar o historico anterior exige migracao [adaptacao controlada dos dados e estrutura], pois alteracoes nas transformacoes podem parecer mudancas de negocio.

Fontes do projeto: DEC-MOD-01, DEC-DELTA-01, US-10, US-11 e Q-03 no vault [pasta de documentacao do projeto]. Referencias tecnicas: [snapshots dbt](https://docs.getdbt.com/docs/build/snapshots) e [conversoes DuckDB](https://duckdb.org/docs/stable/sql/expressions/cast).
