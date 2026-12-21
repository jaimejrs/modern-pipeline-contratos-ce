# US-07 — API e cadastro S3 para Raw

A ingestão grava lotes imutáveis em `lake-dev`. Sem opções, os comandos
mantêm a janela do piloto, de **01 a 30/11/2026**, e o objeto público
`unidade_gestora_202612050722.csv`. O SCRUM-118 acrescenta os parâmetros
para o histórico integral e para intervalos de assinatura. A execução do
histórico completo no MinIO corresponde ao SCRUM-119.

## Preparação no servidor (Jaime)

Após o merge e `git pull --ff-only origin main`, na raiz do projeto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-ingestion.txt
APP_ENV=dev .venv/bin/python -m unittest discover -s tests -v
```

Carregue no seu shell os valores locais de `MINIO_ENDPOINT`,
`MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY` e `MINIO_BUCKET_DEV=lake-dev`.
O programa **não** lê o arquivo `.env` automaticamente. Não copie as
credenciais para o terminal compartilhado, para logs ou para o Git. Use um
usuário de serviço restrito ao `lake-dev` quando disponível.

## Comandos de ingestão

```bash
APP_ENV=dev .venv/bin/python -m ingestion.raw_pilot unidades
APP_ENV=dev .venv/bin/python -m ingestion.raw_pilot contratos
```

Para o acervo completo acessível pela API, inclua `--all-history` e
informe um limite explícito de páginas. O limite é um controle de segurança.
Se a origem informar mais páginas, o comando aborta antes da segunda
consulta. Em 20/12/2026, as duas páginas sondadas informaram 6.370 páginas
e 636.943 registros. Confira o volume atual antes da carga.

```bash
APP_ENV=dev CODE_VERSION="$(git rev-parse --short HEAD)" \
  .venv/bin/python -m ingestion.raw_pilot contratos --all-history --max-pages 7000
```

O modo integral preserva as linhas com assinatura ausente ou inválida.
A API é paginada e pode mudar durante a captura. O extrator rejeita
numeração inesperada, ID ausente ou repetido e divergência de contagem.
Os IDs são conferidos em SQLite temporário em disco. Antes de declarar a
cobertura integral, reconcilie os manifestos com o inventário e registre
variações da fonte ocorridas durante a leitura.

### SCRUM-119 · Carga histórica com retomada

Use este comando para a carga operacional. O inventário fica em disco
durável fora do Git e deve ser acessível apenas ao usuário da execução.

```bash
APP_ENV=dev CODE_VERSION="$(git rev-parse --short HEAD)" \
  .venv/bin/python -m ingestion.raw_history \
  --state-dir "$HOME/.local/state/conecta-bi/scrum119" --max-pages 7000
```

Para reaproveitar o lote Raw do cadastro aprovado, acrescente
`--reuse-csv-manifest raw/.../source=unidades/batch=.../_manifest.json`
com a chave completa no `lake-dev`. O comando baixa o CSV original e
confere hash, chaves `(ano, codigo)` e conteúdo antes de iniciar a API.

Repita o mesmo comando, versão e diretório de estado para retomar. Cada
página confirmada é persistida com suas chaves e seu resumo. Ao reabrir
uma captura incompleta, o comando confere os totais da API e o conteúdo
da primeira e da última página persistida. Divergências interrompem a
execução. A API não oferece um snapshot transacional, e essa verificação
cobre as páginas consultadas como referência.

O inventário completo é publicado por mês de assinatura com uma janela
separada para assinaturas ausentes ou inválidas. A retomada verifica
manifestos completos e seus arquivos antes de reutilizá-los. Um prefixo
de tentativa parcial sem manifesto permanece fora do consumo da Bronze.
O `report.json` no diretório de estado só é gerado após conciliar todas
as janelas. Ele associa contagens e manifestos por janela e registra a
conferência por ID dos contratos e por chave anual do cadastro.
Para consumir esta carga histórica na Bronze, use as chaves de manifesto
listadas nesse relatório. Os lotes de piloto no mesmo bucket podem cobrir
datas presentes no histórico.

Para ensaios, recargas ou incrementais por assinatura, informe as duas
datas inclusivas em ISO. O extrator as envia em `DD/MM/AAAA`. O limite
padrão das janelas continua sendo 40 páginas e pode ser aumentado.

```bash
APP_ENV=dev CODE_VERSION="$(git rev-parse --short HEAD)" \
  .venv/bin/python -m ingestion.raw_pilot contratos \
  --start-date 2024-06-01 --end-date 2024-06-30 --max-pages 60
```

O comando `unidades` lê todas as linhas do objeto aprovado. Para selecionar
outra versão, informe juntos `--csv-object` (nome do arquivo no mesmo
bucket público) e `--csv-sha256` (hash aprovado de 64 dígitos hexadecimais).
Uma divergência de hash encerra a carga antes da gravação. A listagem de
outros objetos do bucket ainda não foi comprovada.

Cada invocação gera `raw/year=AAAA/month=MM/day=DD/source=.../batch=.../`.
O dlt escreve Parquet comprimido no dataset `load_<batch_id>`, tabela
`raw_records`. Cada linha contém `payload_json` fiel ao documento da
origem (CSV com todos os valores como texto), além de eventuais campos
técnicos do dlt. O último objeto escrito é `_manifest.json` com lista
e contagem dos Parquet, origem, datas, hash do CSV e resultado completo.
Para contratos, a origem registra modo, limites solicitados quando
aplicáveis, páginas e registros declarados pela API, menor e maior
assinatura observadas e quantidade de linhas sem assinatura válida.
Uma janela confirmada como vazia tem manifesto completo com zero linhas
e lista de arquivos vazia quando o dlt não gravar Parquet.
**Bronze deve consumir somente os arquivos listados em manifestos completos.**
Se ocorrer erro, os objetos parciais continuam sem manifesto e não devem
ser consumidos; uma reexecução cria outro batch. Limpeza de lotes órfãos
requer procedimento próprio.

## Conferência e evidência

- Verifique que ambos os comandos retornaram `lake-dev`, prefixo e
  contagem. O CSV deve ter 5.023 linhas e o SHA-256 de EV-S3-01; se a
  origem mudar, a execução falhará até revisão consciente do objeto.
- No MinIO, veja cada `_manifest.json` e a soma de `files[].rows`.
  Compare `extracted_rows` com a soma, sem publicar linhas com CNPJ.
- Anote duração, pico de RAM/RSS, tamanho dos arquivos, páginas lidas,
  erros saneados e hash/contagens na evidência da US-07. O piloto de
  novembro comprova somente aquela janela e a versão do CSV registrada.

Referências: [[DEC-US07-RAW-01 - Proposta de ingestão para Raw]],
[[EV-API-01]], [[EV-S3-01 - Perfil do cadastro de unidades gestoras]].

