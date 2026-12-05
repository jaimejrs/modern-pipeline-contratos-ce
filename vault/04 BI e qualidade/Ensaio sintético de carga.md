---
id: "ENSAIO"
tipo: "exemplo"
estado: "exemplo-sintetico"
resumo: "Exercício sintético com repetição de lote, cadastro duplicado, órfão e alteração legítima."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "area/bi"
  - "tema/conciliacao"
  - "tema/historico"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
---

# Ensaio sintético de carga

> [!example] Exemplo didático  
> Os identificadores e valores abaixo foram criados para testar a lógica. Guarde evidências de execução real em um registro próprio.

## Entrada do primeiro lote sintético

| Contrato | Código do órgão | Fornecedor | Valor de exemplo |
| --- | --- | --- | ---: |
| C-A | `007` | F-A | 100,00 |
| C-B | `009` | F-B | 50,00 |
| C-C | `099` | F-A | 30,00 |

O cadastro sintético contém duas linhas para `007`, uma para `009` e nenhuma para `099`. Para este exercício as duas descrições de `007` são iguais. Se divergirem, a equipe aplica o critério de desempate validado em [[Q-03 - Códigos e desempate do cadastro]].

## Resultado esperado do exercício

| Situação | Contratos distintos | Total | Contratos sem órgão | Leitura |
| --- | ---: | ---: | ---: | --- |
| Primeira carga | 3 | 180,00 | 1 | O grupo de órgão ausente preserva 30,00. |
| Mesma entrada reprocessada | 3 | 180,00 | 1 | A repetição deixa contagem e valor estáveis. |
| Nova versão legítima de C-A, de 100,00 para 120,00 | 3 | 200,00 | 1 | A visão corrente varia +20,00. O histórico conserva o valor antigo. |

Com um join que mantenha as duas linhas de `007`, o primeiro total subiria a 280,00 e a saída teria quatro linhas, embora ainda houvesse três contratos distintos. Conferir apenas `COUNT(DISTINCT contrato)` deixaria esse erro passar. Na primeira carga, F-A tem dois contratos e 130,00; F-B tem um contrato e 50,00.

**Aplicação.** Use este cenário para desenhar testes de [[US-10 - Silver e cadastro de órgãos]], [[US-16 - Primeira conciliação]] e [[US-20 - Teste de reexecução e alteração]]. Para uma execução do projeto, substitua esses números pelo resultado medido e vincule o registro à versão e à consulta. [[Matriz de reconciliação]]
