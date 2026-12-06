---
id: "Q-03"
tipo: "questao"
estado: "aberto"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Registrou cardinalidade do cadastro e divergência de 54 pares gestora-órgão."
apoio_ia: "ChatGPT"
resumo: "Como preservar zeros, definir largura válida e obter uma descrição por código quando o S3 contém duplicatas?"
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "tema/orgaos"
  - "tema/decisao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
aliases:
  - "Q-03"
responsaveis:
  - "Análise de Dados e Engenharia"
---

# Q-03 - Códigos e desempate do cadastro

## Pergunta a resolver

Como preservar zeros, definir largura válida e obter uma descrição por código quando o S3 contém duplicatas?

## O que os documentos estabelecem

O caso exige integridade, preservação de zeros e tratamento de órfãos. A arquitetura cita VARCHAR/LPAD e a chave sentinela -1. O critério de desempate depende dos campos reais.

## Evidência observada

No CSV observado em 06/12/2026, `codigo` tem seis caracteres, não se repete em `(ano,codigo)` e pode começar por zero. `codigoorgao` tem oito caracteres e se repete entre unidades: 4.353 linhas excedentes na contagem por `(ano,codigoorgao)`. Em 200 contratos de novembro de 2026, `cod_gestora` da API apareceu em `codigo` de 2026 em 200 casos; somente 146 pares `cod_gestora` + `cod_orgao` corresponderam a `codigo` + `codigoorgao`. Não foi aprovado um join: investigar os 54 desencontros, outros anos e a semântica de `ano`. [[EV-S3-01 - Perfil do cadastro de unidades gestoras]]

## Como fechar a questão

Comparar larguras e duplicatas, distinguir descrições idênticas de conflitantes, definir desempate verificável e documentar rejeições. Validar contagem e valor antes/depois do join.

Papel sugerido para conduzir a validação · Análise de Dados e Engenharia.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[product_backlog_building|Product Backlog Building]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]] · [[Fonte - Cadastro de órgãos no S3]] · [[Regras de integração e histórico]] · [[IND-02 - Concentração por órgão]] · [[IND-06 - Contratos sem órgão correspondente]] · [[US-10 - Silver e cadastro de órgãos]]
