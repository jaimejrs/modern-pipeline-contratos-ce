---
id: "US-05"
tipo: "historia"
estado: "planejado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou a evidência de cardinalidade da Bronze histórica aos critérios de grão e chave."
apoio_ia: "ChatGPT"
resumo: "Desenhar modelo dimensional (Star Schema), granularidade da Fato e regras de associação (zeros à esquerda, órfãos, SCD2)"
tags:
  - "projeto/conecta-bi"
  - "tema/backlog"
  - "area/dados"
fontes:
  - "[[product_backlog_building]]"
aliases:
  - "US-05"
sprint: "[[Sprint 1 - Base e exploração]]"
epico: "[[EP03 - Modelagem e qualidade do DW]]"
responsaveis:
  - "Análise de Dados"
insumos_sugeridos:
  - "[[US-04 - Exploração da API e do S3]]"
evidencias:
  - "[[EV-BR-05 - Validação histórica de id e isn_sic]]"
  - "[[EV-MOD-01 - Ensaio de associação e totais]]"
---

# US-05 - Grão e modelo dimensional

## História do PBB

Desenhar modelo dimensional (Star Schema), granularidade da Fato e regras de associação (zeros à esquerda, órfãos, SCD2)

## Critério de aceite principal

Diagrama e contrato de dados aprovados pela equipe. ^aceite

**Responsável no PBB** · Analista de Dados. Origem em [[product_backlog_building|Product Backlog Building]], §3, Sprint 1, US-05.

## Preparar a validação

O diagrama, os campos e as regras propostas estão em [[DEC-MOD-01 - Modelo Silver e Gold]]. A comparação entre as junções e o teste dos totais estão em [[EV-MOD-01 - Ensaio de associação e totais]]. O aceite da equipe segue pendente.

**Evidência sugerida** · Diagrama, frase do grão, contrato de dados e registro da validação pela equipe.

Contexto técnico ou de negócio · [[Modelo dimensional e linhagem]] · [[Dicionário e mapeamento origem-destino]] · [[Q-02 - Grão, chaves e versão da fato]] · [[Q-03 - Códigos e desempate do cadastro]]

Insumos sugeridos para o planejamento · [[US-04 - Exploração da API e do S3]]. Confirme essas dependências no Jira.

Registre a execução com [[Modelo - Evidência de validação]] e vincule a evidência nesta história. Confira a Definition of Done em [[Backlog e fluxo no Jira#Condições para Done]].
