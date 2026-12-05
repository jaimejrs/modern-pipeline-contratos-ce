---
id: "ENT"
tipo: "guia"
estado: "documentado"
resumo: "Critérios de avaliação, artefatos e evidências para a demonstração."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/evidencia"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[cronograma_do_projeto]]"
---

# Entrega final e avaliação

| Critério da mentoria | Material a reunir | Histórias |
| --- | --- | --- |
| Integração e execução | Código, dependências, configuração de exemplo, instruções, log de lote saneado e segunda execução comparável. | [[US-07 - Extração para Raw]] · [[US-09 - Orquestração no Airflow]] · [[US-20 - Teste de reexecução e alteração]] |
| Modelagem e qualidade | Modelos de stage e DW, SQL, grão, mapeamento, dicionário, órfãos e rejeições com motivos. | [[US-05 - Grão e modelo dimensional]] · [[US-10 - Silver e cadastro de órgãos]] · [[US-11 - Histórico e camada Gold]] · [[US-21 - Catálogo e linhagem dbt]] |
| Indicadores e painel | PBIX, catálogo com fórmulas, seis perguntas e conciliação com o DW. O PBB prevê PBIP versionado. | [[US-14 - Conexão oficial do Power BI]] · [[US-15 - Medidas e painel do MVP]] · [[US-17 - Contratos próximos do vencimento]] · [[US-18 - Qualidade e órgãos sem correspondência]] · [[US-22 - Catálogo de indicadores e conciliação]] |
| Documentação e colaboração | README reproduzido por outro integrante, limitações, decisões, responsáveis e contribuição de cada um. | [[US-23 - README e reprodutibilidade]] · [[US-24 - Release e backup da Gold]] |

## Conferência para a apresentação

- [ ] Identificar a versão do repositório ou da pasta usada na demonstração.
- [ ] Conferir a correspondência entre o PBIX de entrega e o PBIP de trabalho. [[Q-07 - Consumo da Gold e formatos do Power BI]]
- [ ] Localizar o resultado da reexecução, do contrato alterado, do órfão e da conciliação. [[Registro de decisões e evidências]]
- [ ] Registrar as limitações e dividir a demonstração. Cada pessoa explica a própria contribuição.

O roteiro sugerido começa pelo problema, segue uma carga das duas fontes, mostra o tratamento do órgão ausente e termina com o cartão do BI conferido no DW. Critérios oficiais em [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]. Datas em [[Cronograma e marcos]].
