# Infraestrutura do servidor (US-02)

O `compose.yaml` reúne MinIO, PostgreSQL para metadados e Airflow 3.4.0 com
`LocalExecutor`. Somente as interfaces MinIO (9000/9001) e Airflow (8080) são
publicadas no IP do Tailscale. O PostgreSQL permanece acessível apenas na rede
interna do Compose. A imagem `conecta-bi/minio:2025-10-15` é construída
localmente a partir do código comunitário MinIO da tag
`RELEASE.2025-10-15T17-29-55Z`; ela não é obtida de um registro público.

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
sudo docker compose config --quiet
```

Não imprimir `.env` em logs ou enviar o arquivo a outras pessoas. Para evitar
duplicação de variáveis, execute as linhas de geração uma única vez. O diretório
`airflow/logs` guarda os logs e o arquivo de senhas geradas pelo gerenciador
simples de autenticação do Airflow; ele está ignorado pelo Git.

## Subida e validação

```bash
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

Os buckets `lake-dev` e `lake-prod` foram criados pelo console MinIO. O
versionamento do `lake-prod` é configurado pela API S3; quando ativado,
monitore o uso do disco porque versões antigas ocupam espaço adicional.
