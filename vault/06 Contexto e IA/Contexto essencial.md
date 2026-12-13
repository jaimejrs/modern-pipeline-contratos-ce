---
id: "CTX-00"
tipo: "contexto"
estado: "orientacao"
resumo: "Resumo portátil do projeto e seleção de contexto por tarefa."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "tema/contexto"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[cronograma_do_projeto]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Atualizou o contexto portátil para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# Contexto essencial

Consulte [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] para distinguir o desenho adotado dos testes pendentes.

## Para enviar à IA

> O Projeto Conecta BI integra contratos do Ceará Transparente com o cadastro de órgãos do Amazon S3 para responder a seis perguntas no Power BI. O desenho documentado usa dlt e Airflow, MinIO, Raw em Parquet imutável e tabelas Delta na Bronze, Silver e Gold. O dbt com DuckDB transforma, o delta-rs persiste e a Silver preserva o SCD2. O BI consome uma publicação validada da estrela. A integração ainda exige prova de conceito. O servidor previsto tem 8 GB de RAM. Preserve zeros nos códigos, deduplique o cadastro antes da junção, retenha órfãos com sk_orgao = -1 e aplique uma versão elegível por contrato e recorte. O indicador mede contratação. Para informar valores pagos, o caso exige dados de pagamento. A Sprint 3 prevê quatro perguntas no MVP de 22/01/2027. Vigências e órfãos chegam ao painel na Sprint 4. Consulte a fonte de cada regra, indique parâmetros pendentes e peça evidência para afirmar que uma entrega foi executada.

## Escolha o menor conjunto que responda à tarefa

| Tarefa | Contexto de trabalho | Primeira fonte para conferir |
| --- | --- | --- |
| Carga ou infraestrutura | [[CTX-01 - Engenharia e operação]] | [[arquitetura_e_stack_tecnologica\|Arquitetura e stack]] ou [[infraestrutura_colaborativa_e_dataops\|Infraestrutura e DataOps]] |
| Regras, histórico ou testes | [[CTX-02 - Modelagem e qualidade]] | [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3\|Caso, p. 3]] e [[arquitetura_e_stack_tecnologica\|Arquitetura e stack]] |
| Indicadores e DAX | [[CTX-03 - Indicadores e Power BI]] | [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4\|Caso, p. 4]] |
| Sprint, aceite ou review | [[CTX-04 - Planejamento e entrega]] | [[product_backlog_building\|Product Backlog Building]] e [[cronograma_do_projeto\|Cronograma original]] |

Para um chat, copie o bloco acima, a seção **Para enviar à IA** do pacote e o trecho primário relevante. Acrescente a pergunta e retire conteúdo de outros papéis. Para um agente com acesso ao vault, indique a ficha da tarefa e permita seguir apenas os links relevantes. Para retomar depois de uma mudança, anexe o registro mais recente com estado, decisão e versão.

## Um bloco que acompanha a fonte

![[Regras de integração e histórico#^orfaos]]

Aqui o Obsidian exibe a regra diretamente da nota que a mantém. Em texto simples, o endereço do bloco indica qual trecho ler. [[AGENTS]] · [[Como navegar e manter o vault]]
