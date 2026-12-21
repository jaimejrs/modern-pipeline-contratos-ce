---
id: "EV-BR-04"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a validação do SCRUM-124 no lake-dev."
apoio_ia: "ChatGPT"
resumo: "Validação operacional do SCRUM-124 com repetição, alteração sintética e lote antigo."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-08 - Bronze idempotente]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-BR-03 - MERGE e proteção contra lotes antigos]]"
  - "[[EV-BR-01 - Inicialização Bronze com a Raw conciliada]]"
  - "[[Q-06 - Buckets e prefixos por ambiente]]"
---

# EV-BR-04 - Ensaio de reexecução do MERGE no lake-dev

## Execução

SCRUM-124, em 20/12/2026 no horário de Brasília. Código executado da `main` após a integração do PR #27, commit `1769e37`. As escritas Delta foram direcionadas a `s3://lake-dev/_validacao/scrum124/64e91d7112/`. As tabelas reais foram consultadas para verificar versão, contagem e os objetos sob cada raiz.

## Recorte e método

Cada tabela de ensaio começou vazia, na versão 0. A carga leu manifestos e Parquet sintéticos fornecidos pelo ensaio, com Parquet em disco privativo no servidor. O caminho normal do `bronze_merge.run` executou o MERGE Delta no MinIO, com o destino redirecionado ao prefixo de teste. Os contratos foram testados por `id` e as unidades por `(ano, codigo)`, com o mesmo código em dois exercícios.

| Etapa, em cada tabela de ensaio | Linhas antes | Linhas depois | Inseridas | Atualizadas | Versão antes → depois |
| --- | ---: | ---: | ---: | ---: | --- |
| Primeira execução | 0 | 2 | 2 | 0 | 0 → 1 |
| Segunda execução do mesmo lote | 2 | 2 | 0 | 0 | 1 → 1 |
| Alteração sintética de uma chave existente | 2 | 2 | 0 | 1 | 1 → 2 |
| Reprocessamento do lote antigo após a alteração | 2 | 2 | 0 | 0 | 2 → 2 |

Conferiu-se o conteúdo completo depois do último reprocessamento. O valor sintético atualizado do contrato passou de 50,00 para 125,00 e permaneceu em 125,00. A unidade sintética manteve o nome atualizado no exercício correto. As duas tabelas do ensaio conservaram duas chaves distintas.

| Tabela real consultada | Linhas antes | Linhas depois | Diferença | Versão Delta antes → depois |
| --- | ---: | ---: | ---: | --- |
| `bronze/contratos/` | 636.943 | 636.943 | 0 | 0 → 0 |
| `bronze/unidades/` | 5.023 | 5.023 | 0 | 0 → 0 |

A lista de chaves dos objetos, seus tamanhos e ETags coincidiu antes e depois nas duas tabelas reais.

## Conclusão

O ensaio no MinIO confirmou idempotência na repetição, atualização de uma única linha por chave e proteção da observação recente após reprocessar o lote antigo. Compare com [[Matriz de reconciliação]].

## Aceite

Em 20/12/2026, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a validação do SCRUM-124. O aceite cobre as duas execuções, a alteração sintética e o reprocessamento do lote antigo em tabelas isoladas, com as contagens, versões e objetos das tabelas reais conferidos antes e depois.
