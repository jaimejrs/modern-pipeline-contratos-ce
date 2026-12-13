---
id: "GLOS"
tipo: "referencia"
estado: "documentado"
resumo: "Vocabulário e equivalências entre enunciado, arquitetura e backlog."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "area/bi"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Distinguiu o histórico por instrumento das versões da tabela e da publicação."
apoio_ia: "ChatGPT"
---

# Glossário do projeto

| Termo | Significado no projeto | Nota |
| --- | --- | --- |
| Stage / staging | Área de preparação pedida no caso. As camadas detalham preservação, consolidação e tratamento. | [[Camadas e metadados de carga]] |
| DW / Gold | Modelo dimensional que alimenta o Power BI. | [[Modelo dimensional e linhagem]] |
| Órfão / órgão não encontrado | Contrato cujo órgão não casa com o cadastro. A especificação prevê `sk_orgao = -1`. | [[IND-06 - Contratos sem órgão correspondente]] |
| Idempotência | Repetir a carga da mesma entrada preserva contagem e total do recorte. | [[Ensaio sintético de carga]] |
| Tabela Delta | Arquivos Parquet cujo conjunto ativo é determinado pelo log de transações da tabela. | [[Camadas e metadados de carga]] |
| Versão Delta / Time Travel | Estado técnico de uma tabela em um commit, consultável enquanto os arquivos e logs necessários existirem. | [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] |
| Publicação Gold | Conjunto testado de versões da fato e das dimensões que o BI lê em uma atualização. | [[Matriz de reconciliação]] |
| SCD2 / snapshot | Histórico por versões e vigência. A fato precisa aplicar a regra temporal antes da soma. | [[Regras de integração e histórico]] |
| PBB / PBI | PBB significa Product Backlog Building. No backlog, PBI designa um item de produto. Power BI é a ferramenta de visualização. | [[Backlog e fluxo no Jira]] |
| PBIP / PBIX | Projeto versionável previsto no PBB e arquivo de entrega exigido pela mentoria. | [[Q-07 - Consumo da Gold e formatos do Power BI]] |
| DoD | Definition of Done, condições para concluir uma história no Jira. | [[Backlog e fluxo no Jira]] |
| Órgão / fornecedor | Ente público contratante e parte contratada. Cada um tem sua análise de concentração. | [[IND-02 - Concentração por órgão]] · [[IND-03 - Contratos e valores por fornecedor]] |
