---
id: "PAP"
tipo: "projeto"
estado: "documentado"
resumo: "Responsabilidades e pontos de passagem entre os três papéis."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "area/engenharia"
  - "area/dados"
  - "area/bi"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# Papéis e entregas

| Papel | Trabalho | Entrega aos colegas |
| --- | --- | --- |
| Engenharia de Dados | Explorar API e S3, tratar paginação e falhas, automatizar cargas e registrar origem, quantidade e erros por lote. | Pipeline executável, stage e DW populados, logs e instruções. Alinha o contrato de entrada com Dados. |
| Análise de Dados | Definir grão, fatos, dimensões, tipos, chaves, associação e histórico. | Modelos, scripts SQL, dicionário, mapeamento origem–destino e consultas de validação. Combina com BI a base de cada medida. |
| Análise de BI | Traduzir as perguntas, modelar no Power BI e criar e conferir filtros e medidas DAX. | PBIX, catálogo e painel com resultados, limitações e recortes explícitos. |

Os nomes individuais devem ser preenchidos pela equipe. Os responsáveis das histórias reproduzem os papéis do PBB. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=2|Caso, p. 2]] · [[product_backlog_building|Product Backlog Building]]

## Pontos de passagem

1. **Engenharia → Dados**. Acordar esquema, identificadores, período e comportamento na reextração. [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]]
2. **Dados → BI**. Confirmar grão da Gold, relações, data e qual versão representa o contrato. [[Modelo dimensional e linhagem]] · [[Dicionário e mapeamento origem-destino]]
3. **Dados + BI → mentoria**. Guardar consulta e leitura do cartão usando o mesmo lote e os mesmos filtros. [[Matriz de reconciliação]]
4. **Cada integrante → equipe**. Mostrar o que construiu, como validou e a entrega de qual colega consumiu. [[Modelo - Review e retrospectiva]]

Na política de IA, Engenharia revisa idempotência, segredos e memória. Dados revisa grão, desempate e totais. BI revisa datas, filtros e cartões. [[polotica_e_guia_de_uso_de_ia|Política de uso de IA]]
