---
id: "CTX-02"
tipo: "contexto"
estado: "orientacao"
resumo: "Contexto para joins, códigos, SCD2 e testes entre as camadas."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "area/dados"
  - "tema/contexto"
  - "tema/conciliacao"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# CTX-02 - Modelagem e qualidade

## Para enviar à IA

> Tarefa de modelagem do Conecta BI. A associação usa código de órgão textual que preserva zeros. O cadastro do S3 deve fornecer uma correspondência elegível por código. Contratos sem par recebem sk_orgao = -1 e mantêm seu valor. A Silver prevê SCD2. Na fato, escolha uma versão elegível por contrato e posição temporal conforme regra validada. Compare contagem de linhas, contratos distintos e soma nos mesmos filtros. Separe regra documentada, parâmetro em aberto e cenário sintético.

**Abra conforme a dúvida.** Join ou zeros → [[Fonte - Cadastro de órgãos no S3]], [[Q-03 - Códigos e desempate do cadastro]] e [[US-10 - Silver e cadastro de órgãos]]. Grão ou histórico → [[Modelo dimensional e linhagem]], [[Q-02 - Grão, chaves e versão da fato]] e [[US-11 - Histórico e camada Gold]]. Totais → [[Matriz de reconciliação]], [[Ensaio sintético de carga]] e [[US-16 - Primeira conciliação]].

**Pergunta de controle.** “Depois de um join, a quantidade distinta ficou estável, mas a soma subiu. Que teste localiza a multiplicação e que trecho do caso fundamenta o aceite?” Indique a consulta esperada e o vínculo à fonte. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] §§3–4
