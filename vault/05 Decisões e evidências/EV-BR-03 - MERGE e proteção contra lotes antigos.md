---
id: "EV-BR-03"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a implementação e os testes do SCRUM-123."
apoio_ia: "ChatGPT"
resumo: "Validação do SCRUM-123 para atualização por chave e precedência da observação mais recente."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-08 - Bronze idempotente]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-BR-01 - Inicialização Bronze com a Raw conciliada]]"
  - "[[EV-BR-02 - Auditoria dos manifestos Raw na Bronze]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
---

# EV-BR-03 - MERGE e proteção contra lotes antigos

## Execução

SCRUM-123, versão `92278da`, em 20/12/2026. A suíte local usou Python 3.14.4 e deltalake 1.6.6 com tabelas Delta temporárias e Parquet sintéticos. A entrada de armazenamento remoto foi simulada. O teste executou o caminho normal da função de carga até o `MERGE` real.

## Recorte e método

O `MERGE` usa o `id` da Bronze de contratos estabelecido no SCRUM-121 e o par textual `(ano, codigo)` das unidades. A menção a ISN na DEC-DELTA-01 corresponde à chave proposta para modelagem. A chave física desta Bronze segue o contrato de dados da EV-BR-01.

Uma chave ausente insere a linha. Uma chave existente atualiza somente quando o `_observed_at` original do lote é estritamente posterior. Uma observação mais recente com o mesmo conteúdo também avança o instante e a linhagem. Para observações com o mesmo instante, prevalece a linha já registrada. Usa-se o fechamento da captura quando gravado no manifesto histórico e, nos demais lotes, o instante de conclusão registrado no manifesto Raw. O instante de carregamento na Bronze fica em `_loaded_at`. [MERGE no delta-rs 1.6.6](https://delta-io.github.io/delta-rs/1.6.6/usage/merging-tables/)

O comando recebe a chave exata de um manifesto completo no `lake-dev`. Valida os Parquet declarados, as chaves e a contagem antes de chamar o escritor. Informe um diretório de trabalho privativo fora do repositório e use as credenciais do ambiente dev. A seleção dos lotes incrementais é responsabilidade de quem chama o comando.

```bash
.venv/bin/python -m ingestion.bronze_merge --manifest "$MANIFESTO_RAW" --work-dir "$ESTADO_PRIVADO"
```

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | --- | --- | --- | --- |
| Alteração posterior e chave nova | 1 atualização e 1 inserção | 1 atualização e 1 inserção | 0 | Delta persistiu duas chaves. |
| Mesmo conteúdo com observação mais recente | Avança a observação | 1 atualização | 0 | O lote intermediário posteriormente ficou sem efeito. |
| Repetição, empate e reprocessamento fora de ordem | 0 atualizações | 0 atualizações | 0 | A versão Delta, a contagem, o valor mais recente e a linhagem ficaram iguais. Inclui janela histórica publicada depois com observação antiga. |
| Cadastro por ano e código e duplicidade no lote | 2 chaves e rejeição do lote inválido | 2 chaves e rejeição | 0 | Preservou os zeros no código e separou os dois exercícios. |
| Testes automatizados locais | 23 aprovados | 23 aprovados | 0 | Ruff e suite de ingestão passaram. |

## Conclusão

A validação sintética local confirmou a política de atualização e reexecução. As tabelas do lake-dev foram preservadas durante o teste. O SCRUM-124 cobre o ensaio operacional com contagens antes e depois.

## Aceite

Em 20/12/2026, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a implementação e os testes do SCRUM-123, incluindo a preservação da observação mais recente após o reprocessamento de um lote antigo.
