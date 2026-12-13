---
id: "CTX-03"
tipo: "contexto"
estado: "orientacao"
resumo: "Contexto para definir medidas, filtros, fronteiras temporais e evidências de conciliação."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "area/bi"
  - "tema/contexto"
  - "tema/indicadores"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Atualizou o contexto portátil para a arquitetura Delta."
apoio_ia: "ChatGPT"
---

# CTX-03 - Indicadores e Power BI

Consulte [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] para distinguir o desenho adotado dos testes pendentes.

## Para enviar à IA

> Tarefa de BI do Conecta BI. O painel responde a seis perguntas sobre contratos do Ceará. Fixe a mesma publicação das quatro tabelas Delta da Gold durante o refresh. O conector permanece em avaliação. No MVP entram total contratado, órgãos por valor, fornecedores por quantidade e valor, e evolução temporal. A Sprint 4 acrescenta vigências próximas e órgãos sem correspondência. O valor contratado descreve a contratação. Antes de propor DAX executável, confirme tabela, coluna, tipos, grão, calendário e filtros. Para vencimentos, declare referência, janela e bordas. Esses parâmetros dependem de decisão. Mostre como comparar o resultado com o DW.

**Recorte mínimo.** Carregue uma ficha de [[Catálogo das seis perguntas]], a questão citada por ela e a linha aplicável de [[Matriz de reconciliação]]. Para vencimentos, use [[IND-05 - Contratos próximos do vencimento]], [[Q-05 - Referência e janela de vencimento]] e [[US-17 - Contratos próximos do vencimento]]. Para concentração por fornecedor, use [[IND-03 - Contratos e valores por fornecedor]] e [[US-15 - Medidas e painel do MVP]].

**Saída esperada.** Pergunta, unidade, população e filtros, proposta de medida, teste SQL × BI e decisões abertas. Quando o esquema físico faltar, escreva em linguagem de negócio ou pseudocódigo com parâmetros explícitos. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]] · [[product_backlog_building|Product Backlog Building]]
