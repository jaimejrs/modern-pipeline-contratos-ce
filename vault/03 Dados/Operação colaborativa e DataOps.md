---
id: "OPS"
tipo: "operacao"
estado: "documentado"
resumo: "Ambientes, colaboração, CI/CD e evidências previstas para a operação no servidor de 8 GB."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/dataops"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Incluiu publicação consistente, recuperação e limpeza das tabelas Delta."
apoio_ia: "ChatGPT"
---

# Operação colaborativa e DataOps

## Ambientes e acessos previstos

| Componente                 | Convenção do guia                                                                       |
| -------------------------- | --------------------------------------------------------------------------------------- |
| Servidor                   | Ubuntu Server com 8 GB de RAM. O guia propõe swap de 4 GB e serviços em Docker.         |
| Equipe                     | Rede privada Tailscale, VS Code Remote-SSH e usuário Linux individual.                  |
| Desenvolvimento            | `lake-dev` com prefixos individuais `dbt_eng/`, `dbt_dados/` e `dbt_bi/`.               |
| Produção                   | `lake-prod`, diretório `/opt/projeto-contratos-prod` e atualização pelo fluxo aprovado. |
| Serviços pela rede privada | MinIO API 9000, console 9001, Airflow 8080 e dbt Docs 8081.                             |

O guia contém procedimentos de configuração e exemplos. A equipe deve guardar os dados de acesso reais fora do vault. [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[Q-06 - Buckets e prefixos por ambiente]]

## Do desenvolvimento à produção

1. Parta da `main` em branch do papel (`feat/eng-`, `feat/dados-` ou `feat/bi-`), valide em desenvolvimento e abra PR.
2. O fluxo prevê uma aprovação de colega e CI no GitHub com gitleaks, ruff, SQLFluff e `dbt parse`.
3. Após o merge, o runner no Ubuntu atualiza o checkout e as dependências, executa `dbt build --target prod` e gera o dbt Docs. O guia descreve esse fluxo como configuração prevista.
4. Ao demonstrar o controle de qualidade, registre a execução, o resultado dos testes e a versão efetivamente disponível ao BI. O PBB exige atualização do painel sem manipulação manual de arquivos. [[US-13 - Entrega contínua em produção]] · [[US-14 - Conexão oficial do Power BI]]

A arquitetura prevê credenciais por variáveis de ambiente e apenas `.env.example` no repositório. O onboarding completo e os exemplos de CI e CD estão no original. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]]

## Publicação e recuperação

Coordenar o trabalho do dbt e do escritor Delta no Airflow. Registrar a versão de cada tabela após gravar e testar o conjunto antes de atualizar o BI. Um resultado positivo do dbt isoladamente não prova que a versão gravada no MinIO passou pela conciliação. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

Proteger o manifesto e os dados, logs e checkpoints necessários à restauração. Preservar o estado dos snapshots e os mapas de chaves. Ensaiar a recuperação em prefixo isolado e reconciliar as quatro tabelas antes de alterar retenção ou limpeza. [[US-24 - Release e backup da Gold]]
