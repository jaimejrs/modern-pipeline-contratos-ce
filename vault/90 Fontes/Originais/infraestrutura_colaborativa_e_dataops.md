# Infraestrutura, Colaboração Remota e DataOps

Este documento descreve a configuração do servidor dedicado (*homelab* Ubuntu Server 8GB RAM), a rede privada via Tailscale, o guia de conexão para os integrantes da equipe e a esteira automatizada de **CI/CD e DataOps**.

---

## 1. Arquitetura de Infraestrutura e Ambientes

A equipe trabalha de forma distribuída conectando-se a um servidor central **Ubuntu Server (8GB RAM)** via rede privada virtual (**Tailscale**). O isolamento de ambientes evita conflitos entre o desenvolvimento individual e os dados oficiais de produção.

```
[Máquina Local: Eng / Dados / BI]
        │
        ▼ (VPN Mesh Tailscale + VS Code Remote-SSH)
┌──────────────────────────────────────────────────────────┐
│ Servidor Ubuntu (8GB RAM)                                │
│                                                          │
│  ├── Usuários Linux Isolados (/home/eng, /dados, /bi)    │
│  │     └── Desenvolvimento individual -> MinIO: lake-dev │
│  │                                                       │
│  ├── Diretório Produção (/opt/projeto-contratos-prod)    │
│  │     └── Atualizado via GitHub Actions Runner          │
│  │                                                       │
│  └── Serviços Docker                                     │
│        ├── MinIO (:9000 API / :9001 Console)             │
│        ├── Apache Airflow (:8080)                        │
│        └── Portal dbt Docs (:8081)                       │
└──────────────────────────────────────────────────────────┘
```

### Isolamento de Dados (Buckets / Schemas)

* **`s3://lake-prod/`:** Dados oficiais atualizados exclusivamente pelo Airflow e pela esteira de CD após aprovação de Pull Requests na branch `main`. Fonte oficial para o Power BI.
* **`s3://lake-dev/`:** Ambiente de experimentação dividido por prefixos/schemas individuais (`dbt_eng/`, `dbt_dados/`, `dbt_bi/`), configurados no `~/.dbt/profiles.yml` de cada usuário.

---

## 2. Provisionamento do Servidor Ubuntu (Admin / Engenheiro)

### 2.1. Otimizações para Servidor com 8GB de RAM

1. **Sistema Operacional:** Ubuntu Server 22.04 ou 24.04 LTS (instalação mínima sem interface gráfica).
2. **Swap de Segurança (4GB):** Evita travamentos por pico de memória (*OOM Killer*) caso o Airflow e o DuckDB executem tarefas pesadas simultaneamente:
   ```bash
   sudo fallocate -l 4G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```
3. **BIOS:** Configurar opção *Restore on AC/Power Loss* como **Power On** para religar automaticamente após quedas de energia.

### 2.2. Instalação do Docker e Tailscale

```bash
# Atualizar sistema e instalar utilitários
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl python3-venv python3-pip

# Instalar Docker
curl -fsSL https://get.docker.com | sh

# Instalar Tailscale
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```
*Após autenticar o Tailscale no servidor, acesse o painel web do Tailscale (`login.tailscale.com`), localize a máquina e utilize a opção **Share** para convidar os e-mails dos demais integrantes.*

### 2.3. Criação de Usuários Distintos e Segurança SSH

Cada integrante possui seu próprio usuário Linux para garantir isolamento de arquivos, credenciais Git e perfis do `dbt`:

```bash
# Criar usuários individuais
sudo adduser engenheiro
sudo adduser analista_dados
sudo adduser analista_bi

# Adicionar ao grupo docker para permitir execução de containers/comandos
sudo usermod -aG docker engenheiro
sudo usermod -aG docker analista_dados
sudo usermod -aG docker analista_bi

# Criar diretório de produção isolado
sudo mkdir -p /opt/projeto-contratos-prod
sudo chown -R engenheiro:engenheiro /opt/projeto-contratos-prod
```

---

## 3. Guia Rápido de Conexão para os Analistas (Tailscale + VS Code)

Siga os passos abaixo na sua máquina pessoal (Windows, Linux ou macOS) para conectar ao ambiente de desenvolvimento remoto:

### Passo 1: Conectar à Rede Privada (Tailscale)

1. Baixe e instale o **Tailscale** em [tailscale.com/download](https://tailscale.com/download).
2. Faça login com o e-mail convidado pelo administrador do servidor e aceite o compartilhamento da máquina.
3. Verifique no ícone do Tailscale se o status está **Connected** e anote o IP privado do servidor (ex.: `100.x.y.z`).

### Passo 2: Configurar Chave SSH (Acesso sem Senha)

1. Abra o terminal (PowerShell no Windows ou Terminal no Mac/Linux) na sua máquina local e gere sua chave:
   ```bash
   ssh-keygen -t ed25519 -C "seu_email@exemplo.com"
   ```
   *(Pressione Enter em todas as perguntas para aceitar o padrão).*
2. Exiba sua chave pública e copie todo o conteúdo:
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
3. Envie a chave pública ao administrador para ser adicionada em `/home/<seu_usuario>/.ssh/authorized_keys` no servidor (ou adicione via `ssh-copy-id <seu_usuario>@100.x.y.z`).

### Passo 3: Configurar o VS Code Remote - SSH

1. Abra o **VS Code** na sua máquina local.
2. Vá na aba de Extensões (`Ctrl + Shift + X`), pesquise e instale **Remote - SSH** (publicada pela Microsoft).
3. Pressione `F1` (ou `Ctrl + Shift + P`), digite **`Remote-SSH: Open SSH Configuration File`** e selecione o arquivo padrão (`~/.ssh/config`).
4. Adicione o bloco abaixo substituindo `<seu_usuario>` e o IP do Tailscale:
   ```text
   Host servidor-contratos
       HostName 100.x.y.z
       User <seu_usuario>
       IdentityFile ~/.ssh/id_ed25519
   ```
5. Salve o arquivo, pressione `F1` novamente e selecione **`Remote-SSH: Connect to Host...`** $\rightarrow$ **`servidor-contratos`**.
6. Uma nova janela do VS Code abrirá já conectada dentro do servidor Ubuntu. Abra o terminal integrado (`Ctrl + '`) e clone o repositório na sua pasta pessoal:
   ```bash
   git clone <URL_DO_REPOSITORIO_GITHUB>
   ```

### Passo 4: Acesso aos Serviços Web e Power BI

Com o Tailscale ativo na sua máquina local, acesse diretamente pelo navegador:
* **Console MinIO (Arquivos/Buckets):** `http://100.x.y.z:9001`
* **Apache Airflow (Orquestração):** `http://100.x.y.z:8080`
* **Catálogo de Dados (`dbt Docs`):** `http://100.x.y.z:8081`

> **Nota para o Analista de BI:** No Power BI Desktop, utilize o IP do Tailscale (`http://100.x.y.z:9000`) para ler os arquivos Parquet da camada Gold ou execute o script de sincronização local apontando para esse endpoint.

---

## 4. Fluxo Colaborativo (GitHub Flow)

1. **Branch Principal (`main`):** Protegida contra commits diretos. Representa o código validado em produção.
2. **Branches de Trabalho:** Cada nova tarefa deve ser criada a partir da `main` seguindo o padrão:
   * `feat/eng-<descricao>` (Ingestão `dlt` / DAGs `Airflow`)
   * `feat/dados-<descricao>` (Modelos `dbt` / Snapshots / Testes)
   * `feat/bi-<descricao>` (Relatório `.pbip` / Catálogo de Indicadores)
3. **Pull Request (PR) e Code Review:**
   * Ao finalizar a tarefa e validar no ambiente `lake-dev`, abra um PR para a `main`.
   * Exige **1 aprovação** de outro integrante da equipe e passagem obrigatória nas verificações automatizadas de CI.

---

## 5. Esteira DataOps (CI/CD com GitHub Actions)

A automação é dividida em **CI** (executado na nuvem do GitHub a cada PR) e **CD** (executado no servidor Ubuntu via *Self-Hosted Runner* após merge na `main`).

### 5.1. Integração Contínua — CI (`.github/workflows/ci_pipeline.yml`)

Valida segurança, padronização e compilação antes de permitir o merge:

```yaml
name: CI - Data Quality & Lint

on:
  pull_request:
    branches: [ main ]

jobs:
  validate-code:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Verificar vazamento de credenciais
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Configurar Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Instalar dependências de validação
        run: |
          pip install ruff sqlfluff dbt-duckdb apache-airflow

      - name: Lint Python (Ingestão e Airflow)
        run: ruff check ingestion/ airflow/

      - name: Validar compilação e SQL do dbt
        working-directory: ./transform
        run: |
          dbt parse --profiles-dir .
          sqlfluff lint models/ --dialect duckdb
```

### 5.2. Entrega Contínua — CD (`.github/workflows/cd_deploy.yml`)

Utiliza um **GitHub Actions Self-Hosted Runner** instalado no servidor Ubuntu (comunicação *outbound*, sem expor portas na internet) para atualizar o ambiente de produção:

```yaml
name: CD - Deploy Produção Servidor

on:
  push:
    branches: [ main ]

jobs:
  deploy-prod:
    runs-on: self-hosted
    steps:
      - name: Atualizar código no diretório de produção
        run: |
          cd /opt/projeto-contratos-prod
          git fetch origin main
          git reset --hard origin/main

      - name: Atualizar dependências Python
        run: |
          /opt/projeto-contratos-prod/.venv/bin/pip install -r /opt/projeto-contratos-prod/requirements.txt

      - name: Executar modelos e testes de qualidade dbt em Produção
        run: |
          cd /opt/projeto-contratos-prod/transform
          /opt/projeto-contratos-prod/.venv/bin/dbt deps
          /opt/projeto-contratos-prod/.venv/bin/dbt build --target prod

      - name: Atualizar Portal de Documentação (dbt Docs)
        run: |
          cd /opt/projeto-contratos-prod/transform
          /opt/projeto-contratos-prod/.venv/bin/dbt docs generate --target prod
```

### 5.3. Controles de Qualidade DataOps

* **Quality Gate na Camada Gold:** O comando `dbt build --target prod` executa modelos e testes (`unique`, `not_null`, `relationships`) sequencialmente. Caso um teste de integridade falhe, o pipeline é interrompido antes de atualizar as tabelas finais consumidas pelo Power BI.
* **Catálogo Vivo:** A cada merge na `main`, a documentação estática do `dbt docs` é regerada e disponibilizada na porta `:8081` via Tailscale, mantendo o dicionário de dados e a linhagem sincronizados com o código.