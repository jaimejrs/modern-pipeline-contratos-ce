---
id: "Q-02"
tipo: "questao"
estado: "aberto"
resumo: "O que representa uma linha da fato, que chave identifica unicamente o contrato e qual versão entra em cada recorte?"
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "tema/modelagem"
  - "tema/historico"
  - "tema/decisao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
aliases:
  - "Q-02"
responsaveis:
  - "Análise de Dados, Engenharia e BI"
---

# Q-02 - Grão, chaves e versão da fato

## Pergunta a resolver

O que representa uma linha da fato, que chave identifica unicamente o contrato e qual versão entra em cada recorte?

## O que os documentos estabelecem

O enunciado exige definir e documentar o grão. A arquitetura prevê SCD2 e menciona fato_contratos como exemplo. O PBB usa fct_contratos. Ambos descrevem uma fato de contratos.

## Como fechar a questão

Testar unicidade da chave candidata em amostra saneada. Comparar um contrato alterado em duas datas. Registrar chave, regra de versão, nome físico e impacto nos totais em ADR e dicionário.

Papel sugerido para conduzir a validação · Análise de Dados, Engenharia e BI.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[product_backlog_building|Product Backlog Building]] · [[Modelo dimensional e linhagem]] · [[Dicionário e mapeamento origem-destino]] · [[Regras de integração e histórico]] · [[US-05 - Grão e modelo dimensional]] · [[US-11 - Histórico e camada Gold]]
