# Infraestrutura do servidor (US-02)

O `compose.yaml` reúne MinIO, PostgreSQL para metadados e Airflow 3.4.0 com
`LocalExecutor`. Somente as interfaces MinIO (9000/9001) e Airflow (8080) são
publicadas no IP do Tailscale. O PostgreSQL permanece acessível apenas na rede
interna do Compose. A imagem `conecta-bi/minio:2025-10-15` é construída
localmente a partir do código comunitário MinIO da tag
`RELEASE.2025-10-15T17-29-55Z`; ela não é obtida de um registro público.

## Monitoramento opcional

O [painel de recursos](../monitoramento/README.md) acompanha o Ubuntu, as sessões Linux e
os serviços do Compose por SSH. O guia explica como medir dbt e DuckDB por execução,
comparar configurações da Silver e criar uma cópia para o Metabase no computador do administrador.

## Cópia da main

O [guia de sincronização](../sincronizacao/README.md) descreve a instalação do timer de cinco minutos, a cópia em `/opt/projeto-contratos-prod/atual`, a consulta do histórico e a restauração manual. O Compose continua usando o diretório em que foi iniciado.

## Preparação no Ubuntu

No diretório do projeto, mantenha `.env` local e fora do Git. Além das variáveis
do MinIO, acrescente as seguintes, geradas no próprio servidor:

```bash
cd ~/modern-pipeline-contratos-ce
umask 077
printf 'AIRFLOW_UID=%s\n' "$(id -u)" >> .env
printf 'AIRFLOW_DB_PASSWORD=%s\n' "$(openssl rand -hex 32)" >> .env
printf 'AIRFLOW_FERNET_KEY=%s\n' "$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')" >> .env
printf 'AIRFLOW_JWT_SECRET=%s\n' "$(openssl rand -hex 32)" >> .env
printf 'AIRFLOW_API_SECRET_KEY=%s\n' "$(openssl rand -hex 32)" >> .env
mkdir -p airflow/logs
install -d -m 0700 airflow/state
sudo docker compose config --quiet
```

Não imprimir `.env` em logs ou enviar o arquivo a outras pessoas. Para evitar
duplicação de variáveis, execute as linhas de geração uma única vez. O diretório
`airflow/logs` guarda os logs e o arquivo de senhas geradas pelo gerenciador
simples de autenticação do Airflow; ele está ignorado pelo Git.
O diretório ignorado `airflow/state` deve pertencer ao usuário cujo UID está
em `AIRFLOW_UID`. Ele preserva o estado da DAG entre reinícios. No `.env`,
configure `MINIO_ACCESS_KEY` e `MINIO_SECRET_KEY` para o serviço acessar
o bucket `lake-dev`. O scheduler usa o endpoint interno `http://minio:9000`.

## Subida e validação

```bash
sudo docker compose build airflow-scheduler
sudo docker compose up airflow-init
sudo docker compose up -d airflow-api-server airflow-scheduler airflow-dag-processor
sudo docker compose ps
```

No Windows conectado ao mesmo tailnet, abra `http://<IP_TAILSCALE>:8080`.
O usuário inicial do Airflow é `jaime`; a senha é gerada localmente no primeiro
início do servidor de API. Leia-a apenas no terminal do servidor:

```bash
cat airflow/logs/simple_auth_manager_passwords.json.generated
```

O gerenciador simples é adequado para o ambiente de desenvolvimento restrito
ao Tailscale. A separação de permissões entre os três integrantes deverá ser
decidida antes de abrir a interface à equipe. Não publicar essas portas na
Internet nem adicionar redirecionamento de portas no roteador.

Para conferir saúde e diagnosticar falhas sem imprimir as credenciais:

```bash
sudo docker compose ps
sudo docker compose logs --tail=60 airflow-api-server airflow-scheduler airflow-dag-processor
```

### DAG Raw → Bronze

A DAG `raw_bronze_lake_dev` nasce pausada e tem apenas disparo manual. Para
um ensaio autorizado no ambiente de desenvolvimento, despause-a e informe
`start_date` e `end_date` no formato `AAAA-MM-DD` e `max_pages` inteiro
positivo. As datas são inclusivas e correspondem à assinatura do contrato.
O limite interrompe a janela se a API declarar mais páginas. Para incluir
um cadastro aprovado, informe o par `csv_object` e `csv_sha256`; caso
contrário a DAG registra a versão Bronze do cadastro existente.

O scheduler processa uma execução e uma tarefa por vez. Fora da DAG,
combine qualquer escrita manual nas mesmas tabelas com o responsável pela
execução. Em caso de falha após esgotar as retentativas, corrija a causa e
limpe a tarefa com falha no **mesmo DagRun**, incluindo tarefas posteriores
marcadas como bloqueadas. Um novo DagRun é recusado enquanto existir lote
pendente. O volume de estado guarda a identidade do lote e os prefixos Raw
reservados. Preserve esse volume para reaproveitar os manifestos no retry.

Se uma janela precisar de outros parâmetros após falhar e o MERGE ainda
não tiver iniciado, encerre a reserva antiga antes de abrir outro DagRun:

```bash
sudo docker compose exec airflow-scheduler python -m ingestion.raw_bronze \
  --cancel-before-merge '<run_id-da-execucao-com-falha>'
```

O comando preserva os objetos Raw e impede que a execução encerrada seja
retomada. Quando o MERGE já tiver iniciado, retome o DagRun original.

Nos logs das tarefas, procure linhas com `metric` seguidas de JSON.
`raw_bronze_batch` identifica a janela, a fonte, a etapa, a tentativa e
o lote, quando existe. Em `phase=captura`, confira linhas e páginas.
Em `phase=merge`, confira linhas de origem, inseridas, atualizadas,
sem alteração e versões Delta. A fase `manifesto` registra a verificação
anterior à escrita e a fase `referencia` registra a versão do cadastro
reutilizado. Para somar linhas, use a fase correspondente ao dado desejado.

`raw_bronze_task` traz situação, duração, pico de RSS do processo e
swap do processo no momento da medição em Linux. Na falha, a tarefa
registra uma categoria saneada. Os eventos usam campos definidos no
código, sem anexar linha da fonte, mensagem original de cliente ou
configuração de acesso.

### Ambiente dbt e leitura da Bronze

A imagem instala as versões de dbt e DuckDB fixadas no
[piloto Silver](../transform/silver_piloto/requirements-piloto.txt) em
`/opt/airflow/dbt-venv`. O Python usado pelo Airflow e pela ingestão
continua com as próprias dependências. As extensões oficiais do DuckDB
são instaladas na construção da imagem.

Para verificar as versões Delta de contratos e unidades a partir do
scheduler, sem disparar a DAG:

```bash
sudo docker compose exec -T airflow-scheduler \
  /opt/airflow/dbt-probe/bronze-check 1 0
```

Os argumentos são, em ordem, a versão de contratos e de unidades. O
comando usa a conta de serviço já configurada no scheduler e mantém a
autenticação do DuckDB em memória. O projeto de verificação usa
`delta_scan` e exibe somente contagens, versão e a referência temporal
agregada. A consulta lê os arquivos ativos nas versões solicitadas.

Para a futura Silver, defina um caminho persistente de banco DuckDB no
volume do executor, dentro de `/opt/airflow/raw-bronze-state/dbt/`. A
verificação da Bronze roda em memória e não cria esse banco.

Os buckets `lake-dev` e `lake-prod` foram criados pelo console MinIO. O
versionamento do `lake-prod` é configurado pela API S3; quando ativado,
monitore o uso do disco porque versões antigas ocupam espaço adicional.
