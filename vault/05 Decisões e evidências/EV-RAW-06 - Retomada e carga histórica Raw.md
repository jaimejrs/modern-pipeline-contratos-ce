---
id: "EV-RAW-06"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o ensaio de retomada no servidor e a conciliação do manifesto do cadastro."
apoio_ia: "ChatGPT"
resumo: "Validação do inventário persistente, retomada e conciliação histórica da Raw no lake-dev."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-07 - Extração para Raw]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-RAW-03 - Parametrização do histórico Raw]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Q-01 - Escopo e acesso às fontes]]"
  - "[[product_backlog_building]]"
---

# EV-RAW-06 - Retomada e carga histórica Raw

## Execução

SCRUM-119, `lake-dev`, versão `5776896`, em 20/12/2026. A captura da API iniciou às 20:54 UTC. O servidor mostrou 201,3 GiB livres para o inventário e o MinIO registrou 201,3 GiB livres na checagem de capacidade anterior. O operador usa o diretório privativo `~/.local/state/conecta-bi/scrum119` no servidor. O comando operacional está em [docs/piloto-ingestao-raw.md](../../docs/piloto-ingestao-raw.md).

## Recorte e método

API sem filtro de assinatura, por `id`. O inventário guarda o documento de origem e o resumo de cada página confirmada. Os lotes são separados por mês de assinatura, incluindo uma janela para assinaturas ausentes ou inválidas. A retomada da captura confere os totais e as páginas inicial e da fronteira do checkpoint. A API pode variar durante a leitura e a verificação de fronteiras tem a cobertura das páginas comparadas.

CSV por `(ano, codigo)`, preservando os valores textuais. O objeto público aprovado em [[EV-S3-01 - Perfil do cadastro de unidades gestoras]] foi baixado e validado pelo SHA-256, com comparação dos registros contra os Parquet do manifesto `raw/year=2026/month=12/day=07/source=unidades/batch=e3c9de6589414a8786ef6512ea3978ce/_manifest.json`.

Para cada manifesto, o código confere identidade do lote, tamanho e rodapé dos arquivos e compara chaves e conteúdo completo com o inventário. Testes incluem substituição de uma chave com contagem fixa, conteúdo alterado, arquivo de tamanho incorreto e reexecução após interromper a publicação de um lote já manifestado.

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| Testes automatizados no servidor | 20 aprovados | 20 aprovados | 0 | Validações de retomada, origem e Parquet executadas. |
| Chaves anuais do CSV | 5.023 | 5.023 | 0 | Conteúdo conciliado, sem chaves ausentes, extras ou duplicadas. |
| Checkpoint do ensaio de interrupção | 30 páginas | 30 páginas | 0 | O servidor retomou com o mesmo inventário e avançou para 34 páginas e 3.400 IDs. |
| API histórica | 636.943 registros em 6.370 páginas declarados no início | Captura em execução na última checagem | Pendente | A lista de manifestos e a conciliação da API dependem da captura e publicação completas. |

## Conclusão

Retomada da captura verificada após interrupção controlada. Na última verificação a execução prosseguia no servidor. O aceite da carga histórica depende do `report.json` com a associação entre janelas e manifestos, das diferenças de chaves e conteúdo zeradas e da revisão por DE - Jaime. Compare com [[Matriz de reconciliação]].
