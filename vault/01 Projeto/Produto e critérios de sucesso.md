---
id: "PROD"
tipo: "projeto"
estado: "documentado"
resumo: "Público, desafio, seis etapas do caso e escopo do MVP."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "area/bi"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
---

# Produto e critérios de sucesso

O gestor público quer saber onde se concentram as contratações e quais vigências pedem atenção. O analista de controle precisa reproduzir totais, localizar registros sem órgão e interpretar o recorte. A mentoria DataDT 360 avalia a solução coletiva e a contribuição individual. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]]

| Etapa do desafio | O que demonstrar |
| --- | --- |
| Exploração | Duas fontes inspecionadas, identificadores conhecidos, período e limitações documentados. |
| Modelagem | Significado de uma linha da fato, chaves, relações e tratamento de versões. |
| Ingestão e stage | Extrações de contratos e órgãos separadas, identificadores preservados e metadados de carga. |
| Integração e DW | Associação por código, dimensões e fato populadas, contagens e valores conciliados. |
| Power BI | Modelo semântico, medidas e confronto com o DW no mesmo recorte. |
| Apresentação | Equipe executa o fluxo e explica decisões, evidências e contribuições. |

Origem das etapas em [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]]. O desenho de stage adotado no projeto está em [[Camadas e metadados de carga]].

## MVP

O PBB fixa o MVP para a review da Sprint 3, em 22/01/2027. Exige as duas fontes até a Gold, idempotência validada, modelo dimensional populado e quatro perguntas conciliadas no Power BI. São valor total, órgãos, fornecedores e evolução temporal. ^mvp

A Sprint 4 acrescenta vigências e contratos sem correspondência. A Sprint 5 concentra documentação, conciliação final, reprodutibilidade e congelamento. Ciência de Dados aparece no enunciado como etapa futura com escopo próprio. [[product_backlog_building|Product Backlog Building]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=2|Caso, p. 2]] · [[Entrega final e avaliação]]
