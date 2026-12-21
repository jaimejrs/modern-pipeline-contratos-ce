---
id: "EV-RAW-06"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a carga e a conciliação do SCRUM-119."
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

SCRUM-119, `lake-dev`, versão `5776896`, em 20/12/2026 no horário de Brasília. A captura da API ocorreu das 17h54 às 21h28 e a primeira conciliação terminou às 21h32. O servidor e o MinIO registraram 201,3 GiB livres na checagem de capacidade. O pico de memória da execução após a retomada foi de 375,5 MiB. O diretório privativo no servidor é `~/.local/state/conecta-bi/scrum119`. O comando operacional está em [docs/piloto-ingestao-raw.md](../../docs/piloto-ingestao-raw.md).

## Recorte e método

API sem filtro de assinatura, por `id`. O inventário guarda o documento de origem e o resumo de cada página confirmada. Os lotes são separados por mês de assinatura, incluindo uma janela para assinaturas ausentes ou inválidas. A retomada da captura confere os totais e as páginas inicial e da fronteira do checkpoint. A API pode variar durante a leitura e a verificação de fronteiras tem a cobertura das páginas comparadas.

CSV por `(ano, codigo)`, preservando os valores textuais. O objeto público aprovado em [[EV-S3-01 - Perfil do cadastro de unidades gestoras]] foi baixado e validado pelo SHA-256, com comparação dos registros contra os Parquet do manifesto `raw/year=2026/month=12/day=07/source=unidades/batch=e3c9de6589414a8786ef6512ea3978ce/_manifest.json`.

Para cada manifesto, o código confere identidade do lote, tamanho e rodapé dos arquivos e compara chaves e conteúdo completo com o inventário. Testes incluem substituição de uma chave com contagem fixa, conteúdo alterado, arquivo de tamanho incorreto e reexecução após interromper a publicação de um lote já manifestado.

O inventário `6b3c29b608034207aabca365606ed39f` contém 292 janelas mensais de contratos com assinaturas de junho de 1993 a dezembro de 2026. A captura não encontrou registros sem assinatura válida. A auditoria adicional consultou os manifestos diretamente no MinIO, confirmou os prefixos relacionados no relatório e verificou o tamanho de 293 objetos Parquet, que somaram 329.998.536 bytes.

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| Testes automatizados no servidor | 20 aprovados | 20 aprovados | 0 | Validações de retomada, origem e Parquet executadas. |
| Chaves anuais do CSV | 5.023 | 5.023 | 0 | Conteúdo conciliado, sem chaves ausentes, extras ou duplicadas. |
| Checkpoint do ensaio de interrupção | 30 páginas | 30 páginas | 0 | O servidor retomou com o mesmo inventário e avançou para 34 páginas e 3.400 IDs. |
| Páginas da API histórica | 6.370 | 6.370 | 0 | Páginas persistidas e limites reconferidos antes da publicação. |
| Chaves da API histórica | 636.943 | 636.943 | 0 | Conteúdo conciliado, sem chaves ausentes, extras ou duplicadas. |
| Manifestos completos | 293 no relatório | 293 no MinIO | 0 | 292 da API e um do cadastro reutilizado. |
| Reexecução do mesmo inventário | Mesmas 293 chaves de manifesto | Mesmas 293 chaves e mesmos 293 Parquet no MinIO | 0 | Revalidação em 38,4 segundos, com identidade e contagem iguais para cada janela. |

## Conclusão

A carga histórica foi conciliada tecnicamente no `lake-dev`. O `report.json` no diretório de estado lista as chaves dos manifestos desta execução para inspeção e consumo posterior. Compare com [[Matriz de reconciliação]].

## Aceite

Em 20/12/2026, DE - Jaime (Jaime Teixeira) aprovou explicitamente a carga histórica e a conciliação do SCRUM-119 no lake-dev nesta conversa.
