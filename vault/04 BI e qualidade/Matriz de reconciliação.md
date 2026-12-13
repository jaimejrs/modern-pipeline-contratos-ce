---
id: "REC"
tipo: "validacao"
estado: "documentado"
resumo: "Protocolo para comparar Bronze, Gold e BI e registrar diferenças no mesmo recorte."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "area/bi"
  - "tema/conciliacao"
  - "tema/evidencia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Incluiu versões Delta, publicação do BI e simulação de falha parcial."
apoio_ia: "ChatGPT"
---

# Matriz de reconciliação

## Fixe o recorte antes de comparar

Fixe o identificador da publicação em todo o refresh e registre a versão Delta de cada entrada e das quatro tabelas Gold conforme [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. Registre período, campo de data, instante de referência, filtros, regra de versão, grão, identificador de lote e atualização do BI. O enunciado pede stage × DW × Power BI. Na primeira rodada do PBB, compare **Bronze × Gold × Power BI**. Defina a população elegível da Bronze, com uma versão por contrato segundo a regra aprovada. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[US-16 - Primeira conciliação]] · [[Camadas e metadados de carga#^comparacao-stage]]

| Verificação | Bronze ou população de referência | Gold e BI | Critério |
| --- | --- | --- | --- |
| Contagem | Contar contratos distintos e inspecionar quantidade de linhas. | Repetir no grão e exibir quantidade com os mesmos filtros. | Diferença de contagem igual a zero no recorte comparável. |
| Valor contratado | Somar uma única versão elegível por contrato. | Comparar SQL com a medida do cartão, usando os valores subjacentes. | Diferença monetária igual a zero na precisão acordada. |
| Órgãos sem correspondência | Encontrar códigos que permanecem sem par após deduplicar o cadastro. | Comparar lista de IDs com a categoria `sk_orgao = -1` e o cartão. | Mesmas chaves e valores preservados. |
| Reexecução | Rodar novamente a mesma entrada e recolher as mesmas medidas. | Comparar contagem, totais e órgãos antes/depois. | Totais e identidades estáveis. Novos logs ou arquivos Raw são esperados. |
| Falha na publicação | Interromper após gravar somente parte da estrela candidata. | Atualizar o painel usando o último manifesto liberado. | O painel mantém as quatro versões anteriores até a promoção integral. |
| Alteração legítima | Identificar o contrato alterado e a diferença esperada. | Conferir histórico e a versão elegível. | Diferença observada explicada apenas pela mudança. Versões antigas preservadas conforme regra. |

## Ficha de resultado

| Recorte e lote | Métrica | Referência | Gold | Power BI | Δ Gold − referência | Δ BI − Gold |
| --- | --- | --- | --- | --- | --- | --- |
| A preencher após a carga | Contagem distinta | — | — | — | — | — |
| A preencher após a carga | Valor contratado | — | — | — | — | — |

Documente nulos críticos, rejeições e exclusões e reconstrua a população de referência. Uma diferença por registros rejeitados exige justificativa e conciliação das populações. Capture a consulta e o contexto do filtro, além do print do painel. Para divergências, confira nesta ordem a atualização do BI, o recorte temporal, as versões, as cardinalidades e a precisão. [[Modelo - Evidência de validação]] · [[Ensaio sintético de carga]] · [[US-20 - Teste de reexecução e alteração]]
