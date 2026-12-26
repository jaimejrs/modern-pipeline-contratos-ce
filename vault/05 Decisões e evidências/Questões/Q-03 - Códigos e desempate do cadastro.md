---
id: "Q-03"
tipo: "questao"
estado: "aberto"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Detalhou a presença dos códigos em outros anos e a concentração das divergências em 2026."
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

No corte completo da [[EV-BR-07 - Associação anual da Bronze e exceções]], 165 instrumentos têm órgão válido sem UG encontrada. Em outros 35, os dois códigos existem, mas a UG aponta para outro órgão. Preservar o vínculo direto de órgão e sinalizar a divergência. O teste de cardinalidade passou. A equivalência semântica e os rótulos ainda exigem validação.

[[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]] separou 31 códigos ausentes em todo o CSV (10.646 instrumentos) e três encontrados somente em outros exercícios (28). Investigar primeiro os códigos de 2026 `24200184`, `24200214` e `24200204`. Preservar a referência anual até validação da semântica.

## Proposta em revisão

O novo ensaio separa as chaves anuais de órgão e gestora. Os nove códigos ausentes em novembro não apareceram nos demais exercícios. O órgão foi encontrado em 303 de 362 elegíveis, o par em 302. A validade do ano de assinatura e dos rótulos institucionais segue em revisão. [[DEC-MOD-01 - Modelo Silver e Gold]] · [[EV-MOD-01 - Ensaio de associação e totais]]

## Como fechar a questão

Comparar larguras e duplicatas, distinguir descrições idênticas de conflitantes, definir desempate verificável e documentar rejeições. Validar contagem e valor antes/depois do join.

Papel sugerido para conduzir a validação · Análise de Dados e Engenharia.

Para encerrar, use [[Modelo - Decisão técnica]], registre a decisão, a data, a justificativa e quem validou. Vincule o registro às notas afetadas.

## Fontes e itens afetados

[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf|Caso da mentoria]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[product_backlog_building|Product Backlog Building]] · [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]] · [[Fonte - Cadastro de órgãos no S3]] · [[Regras de integração e histórico]] · [[IND-02 - Concentração por órgão]] · [[IND-06 - Contratos sem órgão correspondente]] · [[US-10 - Silver e cadastro de órgãos]]
