---
id: "CTX-01"
tipo: "contexto"
estado: "orientacao"
resumo: "Contexto portátil para ingestão, reexecução, operação e implantação."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "area/engenharia"
  - "tema/contexto"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Atualizou o contexto portátil para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# CTX-01 - Engenharia e operação

Consulte [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] para distinguir o desenho adotado dos testes pendentes.

## Para enviar à IA

> Tarefa de Engenharia do Conecta BI. A API paginada fornece contratos e o S3 externo fornece o cadastro de órgãos. O dlt grava a Raw por extração. A Bronze Delta usa MERGE e metadados de origem, lote, instante e hash. As tabelas Silver e Gold também usam Delta no desenho escolhido. O dbt e o DuckDB transformam os dados. Validar a escrita via delta-rs e a retomada de cada lote no Airflow. O desenho prevê MinIO por ambiente num servidor Ubuntu de 8 GB. Leia o aceite da história. Se a dúvida envolver bucket, prefixo ou limite da API, indique o que carece de confirmação. Entregue uma proposta verificável, o comportamento em reexecução e a evidência saneada a coletar.

| Quando a tarefa envolver | Seleção mínima |
| --- | --- |
| Acesso, escopo ou paginação | [[Fonte - Contratos do Ceará Transparente]] + [[Fonte - Cadastro de órgãos no S3]] + [[US-04 - Exploração da API e do S3]] |
| Retry, lote repetido ou alteração | [[Camadas e metadados de carga]] + [[Regras de integração e histórico#^idempotencia]] + [[US-08 - Bronze idempotente]] |
| Promoção a produção | [[Operação colaborativa e DataOps]] + [[Q-06 - Buckets e prefixos por ambiente]] + [[US-13 - Entrega contínua em produção]] |

**Exemplo de pedido.** “Revise a regra de retry da US-08. Separe a repetição de uma atualização legítima. Qual métrica observar antes e depois?” Envie esquema e erro saneado. Use amostra sintética se necessário. Fontes primárias em [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] §§3–4 e [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] §§4–5.
