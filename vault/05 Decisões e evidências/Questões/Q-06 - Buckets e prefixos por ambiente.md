---
id: "Q-06"
tipo: "questao"
estado: "aberto"
resumo: "Como endereçar fisicamente cada camada em desenvolvimento e produção?"
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/dataops"
  - "tema/decisao"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
aliases:
  - "Q-06"
responsaveis:
  - "Engenharia de Dados"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou os caminhos estáveis da Bronze no lake-dev e a validação da migração."
apoio_ia: "ChatGPT"
---

# Q-06 - Buckets e prefixos por ambiente

## Pergunta a resolver

Como endereçar fisicamente cada camada em desenvolvimento e produção?

## O que os documentos estabelecem

A arquitetura ilustra s3://raw/, s3://bronze/, s3://silver/ e s3://gold/. O guia de infraestrutura prevê lake-dev e lake-prod e prefixos individuais em desenvolvimento.

## Efeito da escolha de Delta

Cada tabela persistida de Bronze, Silver e Gold requer uma raiz Delta própria. Separar as raízes de tabelas, os lotes Raw e os manifestos de publicação. Testar isolamento entre ambientes, acesso ao log e arquivos ativos. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

## Decisão para a Bronze no lake-dev

Em 20/12/2026, DE - Jaime (Jaime Teixeira) definiu nesta conversa os endereços compartilhados abaixo. Os caminhos identificam as entidades e independem da pessoa e da tarefa que publicou a tabela.

| Tabela Delta | Raiz de consumo no lake-dev | Linhas na origem | Linhas no destino | Versão Delta |
| --- | --- | ---: | ---: | ---: |
| Contratos | `s3://lake-dev/bronze/contratos/` | 636.943 | 636.943 | 0 |
| Unidades gestoras | `s3://lake-dev/bronze/unidades/` | 5.023 | 5.023 | 0 |

A migração copiou cinco Parquet ativos e os dois logs Delta, com verificação SHA-256 por objeto e releitura das tabelas antes e depois. Os logs foram publicados depois dos dados de cada tabela. O antigo prefixo `bronze/jaime/scrum121/` foi preservado como referência do ensaio e ponto de retorno. Para o histórico da carga, consulte [[EV-BR-01 - Inicialização Bronze com a Raw conciliada]].

A Q-06 segue aberta para os demais endereços, a matriz de permissões e o vínculo com os perfis de dbt e a DAG.

## Como fechar a questão

Registrar uma matriz ambiente × camada × prefixo, as permissões esperadas e o endereço de consumo oficial. Validar dois caminhos de teste e ligar a decisão aos perfis de dbt e à DAG.

Papel sugerido para conduzir a validação · Engenharia de Dados.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[product_backlog_building|Product Backlog Building]] · [[Camadas e metadados de carga]] · [[Operação colaborativa e DataOps]] · [[US-02 - MinIO e Airflow]] · [[US-13 - Entrega contínua em produção]] · [[US-14 - Conexão oficial do Power BI]]
