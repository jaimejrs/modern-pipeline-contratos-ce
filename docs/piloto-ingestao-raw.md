# Piloto US-07 — API e cadastro S3 para Raw

Executa a janela de assinatura **01 a 30/11/2026** e o objeto público
`unidade_gestora_202612050722.csv` em `lake-dev`. Este piloto não define
o período oficial da US-04 nem agenda uma DAG. A carga não foi executada no
servidor pelo PR; registre evidência somente depois de medir o resultado.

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

## Execução

```bash
APP_ENV=dev .venv/bin/python -m ingestion.raw_pilot unidades
APP_ENV=dev .venv/bin/python -m ingestion.raw_pilot contratos
```

A API informa 2.713 registros e 28 páginas no perfil de 04/12/2026,
mas pode mudar; o extrator confere os totais da execução atual. Limite
padrão: 40 páginas. `--max-pages 2` é um **teste de falha de limite**,
não uma carga parcial válida.

Cada invocação gera `raw/year=AAAA/month=MM/day=DD/source=.../batch=.../`.
O dlt escreve Parquet comprimido no dataset `load_<batch_id>`, tabela
`raw_records`. Cada linha contém `payload_json` fiel ao documento da
origem (CSV com todos os valores como texto), além de eventuais campos
técnicos do dlt. O último objeto escrito é `_manifest.json` com lista
e contagem dos Parquet, origem, datas, hash do CSV e resultado completo.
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
  erros saneados e hash/contagens na evidência da US-07. Uma carga de
  novembro não satisfaz o aceite de todo o período ainda não acordado.

Referências: [[DEC-US07-RAW-01 - Proposta de ingestão para Raw]],
[[EV-API-01]], [[EV-S3-01 - Perfil do cadastro de unidades gestoras]].

