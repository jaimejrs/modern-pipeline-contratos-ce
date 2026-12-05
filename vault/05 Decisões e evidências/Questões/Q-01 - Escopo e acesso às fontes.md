---
id: "Q-01"
tipo: "questao"
estado: "aberto"
resumo: "Quais endpoint, bucket/caminho, formatos, período de análise e frequência de atualização serão utilizados?"
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/fontes"
  - "tema/decisao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
aliases:
  - "Q-01"
responsaveis:
  - "Engenharia de Dados e mentoria"
---

# Q-01 - Escopo e acesso às fontes

## Pergunta a resolver

Quais endpoint, bucket/caminho, formatos, período de análise e frequência de atualização serão utilizados?

## O que os documentos estabelecem

O caso indica a API de contratos e o cadastro de órgãos no Amazon S3. Solicita acordo com o mentor antes da implementação. O PBB prevê o documento docs/escopo_fontes.md.

## Como fechar a questão

Inventariar paginação, filtros, limites, parâmetros e metadados de versão. Registrar data da consulta, restrições e validação da mentoria. As credenciais ficam fora do documento.

Papel sugerido para conduzir a validação · Engenharia de Dados e mentoria.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[product_backlog_building|Product Backlog Building]] · [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] · [[US-04 - Exploração da API e do S3]] · [[US-07 - Extração para Raw]]
