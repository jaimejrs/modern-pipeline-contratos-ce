---
id: "Q-03"
tipo: "questao"
estado: "aberto"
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

## Como fechar a questão

Comparar larguras e duplicatas, distinguir descrições idênticas de conflitantes, definir desempate verificável e documentar rejeições. Validar contagem e valor antes/depois do join.

Papel sugerido para conduzir a validação · Análise de Dados e Engenharia.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[product_backlog_building|Product Backlog Building]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]] · [[Fonte - Cadastro de órgãos no S3]] · [[Regras de integração e histórico]] · [[IND-02 - Concentração por órgão]] · [[IND-06 - Contratos sem órgão correspondente]] · [[US-10 - Silver e cadastro de órgãos]]
