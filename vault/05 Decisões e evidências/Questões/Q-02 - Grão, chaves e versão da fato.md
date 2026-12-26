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
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Registrou a relação 1:1 na Bronze e delimitou o teste pendente com alteração de negócio."
apoio_ia: "ChatGPT"
---

# Q-02 - Grão, chaves e versão da fato

## Pergunta a resolver

O que representa uma linha da fato, que chave identifica unicamente o contrato e qual versão entra em cada recorte?

## O que os documentos estabelecem

O enunciado exige definir e documentar o grão. A arquitetura prevê SCD2 e menciona fato_contratos como exemplo. O PBB usa fct_contratos. Ambos descrevem uma fato de contratos.

## Proposta em revisão

A proposta usa uma versão corrente por ISN, com contratos e rateios. A amostra inicial de 600 instrumentos foi ampliada para os dois cortes completos da Bronze. [[DEC-MOD-01 - Modelo Silver e Gold]] · [[EV-MOD-01 - Ensaio de associação e totais]]

## Evidência de identidade

Em 26/12/2026, [[EV-BR-05 - Validação histórica de id e isn_sic]] registrou 636.943 pares únicos de `id` e `isn_sic` em cada corte e na união de v0 e v1. Dos 636.943 IDs comparáveis, 218 foram reobservados em outro lote. Nenhum trocou de ISN. A reextração preservou o conteúdo de negócio.

## Como fechar a questão

Comparar duas observações do mesmo instrumento com mudança de negócio confirmada. Conferir as duas chaves, o fechamento da versão anterior e a existência de uma única versão corrente. Reaplicar o lote e verificar que o histórico e os totais permanecem estáveis. Registrar chave, regra de versão, nome físico e impacto nos totais em ADR e dicionário.

Papel sugerido para conduzir a validação · Análise de Dados, Engenharia e BI.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[product_backlog_building|Product Backlog Building]] · [[Modelo dimensional e linhagem]] · [[Dicionário e mapeamento origem-destino]] · [[Regras de integração e histórico]] · [[US-05 - Grão e modelo dimensional]] · [[US-11 - Histórico e camada Gold]]
