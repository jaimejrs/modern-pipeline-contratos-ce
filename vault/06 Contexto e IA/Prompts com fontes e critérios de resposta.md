---
id: "PROMPTS"
tipo: "guia"
estado: "orientacao"
resumo: "Pedidos reutilizáveis e um exemplo com resposta esperada para detectar invenções."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "tema/contexto"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# Prompts com fontes e critérios de resposta

## Modelagem e documentação

> Usando o esquema saneado que anexei, a US-10 e a página 3 do caso, proponha descrições para o schema.yml e testes dbt. Para cada teste indique a regra, a chave, a evidência que detectaria o erro e a fonte. Deixe campos ausentes em aberto.

## Revisão de código da equipe

> Leia a US do trecho e o pacote do papel. Revise com os critérios de legibilidade da política de IA e ponytail. Identifique a menor alteração que preserva grão, idempotência e consumo compatível com o servidor de 8 GB. Separe achados observados de pontos que exigem execução local.

## Conciliação

> Compare a consulta e o cartão saneados anexos para o mesmo lote. Liste os filtros e o grão identificáveis. Localize a primeira camada em que surge diferença, ou indique a medida que falta para localizá-la. Proponha um teste e cite o item do backlog. Use os rótulos “esperado” e “observado”.

## Catálogo DAX

> Com a ficha do indicador e a estrutura real do modelo, descreva a unidade, a população, a lógica de filtro e a consulta de conferência. Proponha DAX somente quando os campos estiverem documentados. Informe quais decisões alterariam o resultado.

## Exemplo de resposta com fonte

**Pergunta** · “Qual data usamos para representar a contratação na evolução mensal?”

**Resposta esperada.** A página 4 do enunciado exige documentar a data de análise. O PBB atribui as regras de data ao refinamento da US-06. O campo físico ainda está em aberto. BI e Dados devem comparar os campos disponíveis e validar a definição antes de fechar a série. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[US-06 - Wireframe e regras temporais]] · [[Q-04 - Data da evolução temporal]]

**Teste de contexto.** Uma resposta que especifique assinatura, publicação ou extração como data oficial precisa apresentar a decisão que a sustenta. Na ausência dessa decisão, registre a lacuna. Para encerrar a sessão, use [[Modelo - Sessão e passagem de contexto]].
