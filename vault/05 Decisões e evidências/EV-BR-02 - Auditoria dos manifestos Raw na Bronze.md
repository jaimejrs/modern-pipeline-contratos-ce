---
id: "EV-BR-02"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a validação do SCRUM-122."
apoio_ia: "ChatGPT"
resumo: "Validação do SCRUM-122 sobre o consumo exclusivo dos manifestos completos e conciliados do SCRUM-119."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-08 - Bronze idempotente]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-RAW-06 - Retomada e carga histórica Raw]]"
  - "[[EV-BR-01 - Inicialização Bronze com a Raw conciliada]]"
  - "[[Q-06 - Buckets e prefixos por ambiente]]"
---

# EV-BR-02 - Auditoria dos manifestos Raw na Bronze

## Execução

SCRUM-122, em 20/12/2026 no horário de Brasília, no `lake-dev`. O ponto de referência foi a `main` integrada em `8f0a7ba`. A auditoria utilizou o carregador `ingestion.bronze_bootstrap` com o código operacional `5ef1671` e os caminhos compartilhados definidos na Q-06. A única diferença entre essas versões no código de ingestão é o prefixo da Bronze.

## Recorte e método

O catálogo Raw foi listado diretamente no MinIO. A seleção permitida veio de `report.json` e foi confrontada com os lotes verificados no inventário SQLite do SCRUM-119. Foram observados separadamente os manifestos completos fora do inventário e os lotes onde havia Parquet sem manifesto.

Para cada entrada selecionada, o carregador valida status, origem, lote, contagem e os Parquet declarados. Cada linha da Delta é comparada ao inventário e ao arquivo Raw por chave, conteúdo e os campos de linhagem. A auditoria registrou as chaves dos manifestos abertos e bloqueou chamadas ao escritor Delta. As simulações alteraram somente os objetos em memória.

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| Manifestos completos do inventário | 293 | 293 no catálogo e abertos uma vez cada | 0 | Inclui o manifesto do CSV reaproveitado e conciliado no SCRUM-119. |
| Manifestos completos fora do inventário | Excluídos da seleção | 3 no bucket | 0 selecionados | A existência de um manifesto completo por si só não autoriza o consumo. |
| Lotes com Parquet sem manifesto | Excluídos da seleção | 1 no bucket | 0 selecionados | A descoberta de Parquet no bucket não alimenta o carregador. |
| Entrada inválida | Rejeição nas três simulações | 3 rejeições | 0 | Status incompleto, proveniência de outro inventário e troca por manifesto externo ao inventário. |
| Contratos por `id` | 636.943 | 636.943 | 0 | 292 manifestos em `bronze/contratos`, versão Delta 0. |
| Unidades por `(ano, codigo)` | 5.023 | 5.023 | 0 | Um manifesto em `bronze/unidades`, versão Delta 0. |
| Chaves ausentes, extras, duplicadas ou com divergência de conteúdo e linhagem | 0 | 0 | 0 | Comparação integral da Bronze com a Raw e o inventário conciliado. |
| Commits Delta criados pela auditoria | 0 | 0 | 0 | Escritor bloqueado e não chamado. |

## Conclusão

A auditoria terminou em 91,8 segundos. As duas tabelas existentes foram conciliadas integralmente e o conjunto de manifestos aberto correspondeu exatamente ao inventário do SCRUM-119. Compare com [[Matriz de reconciliação]].

## Aceite

Em 20/12/2026, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a validação do SCRUM-122, que confirmou o consumo exclusivo dos 293 manifestos completos e conciliados do SCRUM-119 no `lake-dev`.
