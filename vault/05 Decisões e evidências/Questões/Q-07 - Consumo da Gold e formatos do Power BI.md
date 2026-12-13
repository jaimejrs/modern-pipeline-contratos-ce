---
id: "Q-07"
tipo: "questao"
estado: "aberto"
resumo: "Qual mecanismo atualizará o modelo a partir da Gold e como será produzida a versão PBIX pedida pela mentoria?"
tags:
  - "projeto/conecta-bi"
  - "area/bi"
  - "tema/dataops"
  - "tema/decisao"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
aliases:
  - "Q-07"
responsaveis:
  - "Análise de BI e Engenharia"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Registrou a restrição de persistência Delta e o teste ainda pendente."
apoio_ia: "ChatGPT"
---

# Q-07 - Consumo da Gold e formatos do Power BI

## Pergunta a resolver

Qual mecanismo atualizará o modelo a partir da Gold e como será produzida a versão PBIX pedida pela mentoria?

## O que os documentos estabelecem

O caso pede PBIX. O PBB prevê desenvolvimento em PBIP e atualização sem manipulação manual de arquivos. O guia de infraestrutura descreve acesso à Gold pela rede privada ou sincronização local.

## Efeito da escolha de Delta

A Gold será persistida em Delta. O refresh deve fixar uma publicação para toda a estrela. Testar acesso por SQL compatível com a versão Delta indicada ou uma exportação automatizada do mesmo conjunto. Evitar leitura de todos os Parquets internos da tabela. A escolha do conector e a entrega PBIX continuam pendentes. [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]

## Como fechar a questão

Demonstrar atualização repetível com fonte e versão identificadas, escolher o mecanismo, conferir o PBIX final e vincular sua versão ao projeto PBIP e ao relatório de conciliação.

Papel sugerido para conduzir a validação · Análise de BI e Engenharia.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[product_backlog_building|Product Backlog Building]] · [[Catálogo das seis perguntas]] · [[Operação colaborativa e DataOps]] · [[US-14 - Conexão oficial do Power BI]] · [[US-22 - Catálogo de indicadores e conciliação]] · [[Entrega final e avaliação]]
