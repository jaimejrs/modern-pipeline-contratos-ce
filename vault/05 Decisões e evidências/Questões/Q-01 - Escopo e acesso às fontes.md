---
id: "Q-01"
tipo: "questao"
estado: "aberto"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Vinculou o ensaio de retomada e a evidência da carga histórica Raw."
apoio_ia: "ChatGPT"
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

## Evidência observada

Em 06/12/2026, o objeto `s3://mentoria-datasets/unidade_gestora_202612050722.csv` respondeu HTTP 200 sem autenticação e continha 5.023 linhas dos anos 2022–2026. O hash, esquema e limites da amostra estão em [[EV-S3-01 - Perfil do cadastro de unidades gestoras]]. Acesso ao objeto não confirma listagem do bucket nem descoberta de futuros arquivos. A mentoria ainda precisa informar política de publicação, frequência, recorte temporal e se o nome do arquivo será estável.

## Escopo interno da Sprint 2

DE - Jaime confirmou em 20/12/2026 a parametrização da carga de todo o acervo acessível da API e do CSV aprovado. A etapa abrange o objeto público completo, com versão identificada por nome e SHA-256. A atualização incremental deverá detectar correções antigas em até sete dias, conforme a checklist aprovada da Sprint 2. [[EV-RAW-03 - Parametrização do histórico Raw]] registra a sondagem da API e os testes de parametrização. O acordo com a mentoria e a comprovação operacional da cobertura e do prazo continuam pendentes.

[[EV-RAW-06 - Retomada e carga histórica Raw]] registra a execução do SCRUM-119 e a comparação por chave de origem com cada manifesto no `lake-dev`.

## Como fechar a questão

Inventariar paginação, filtros, limites, parâmetros e metadados de versão. Registrar data da consulta, restrições e validação da mentoria. As credenciais ficam fora do documento.

Papel sugerido para conduzir a validação · Engenharia de Dados e mentoria.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[product_backlog_building|Product Backlog Building]] · [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] · [[US-04 - Exploração da API e do S3]] · [[US-07 - Extração para Raw]]
