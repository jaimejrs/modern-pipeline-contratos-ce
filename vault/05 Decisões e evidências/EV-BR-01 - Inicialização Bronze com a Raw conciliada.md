---
id: "EV-BR-01"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2026-12-20"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-20"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a migração e a validação da Bronze no lake-dev."
apoio_ia: "ChatGPT"
resumo: "Contrato de dados e validação da carga inicial Bronze pelo inventário do SCRUM-119."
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
  - "[[Camadas e metadados de carga]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Q-06 - Buckets e prefixos por ambiente]]"
---

# EV-BR-01 - Inicialização Bronze com a Raw conciliada

## Execução

SCRUM-121 em `lake-dev`, versão `5ef1671`. Consulte a EV-RAW-06 para os totais e o inventário de entrada. As duas tabelas Delta foram inicialmente gravadas sob `s3://lake-dev/bronze/jaime/scrum121/`. Os caminhos compartilhados e a validação da migração estão em [[Q-06 - Buckets e prefixos por ambiente]].

A execução terminou com código 0 em 147 segundos, incluindo instalação isolada da dependência e testes no servidor. O pico de memória dos processos filhos foi de 3.166,1 MiB. O escritor usou o suporte a gravação condicional do Delta para MinIO. [Documentação do delta-rs para MinIO](https://delta-io.github.io/delta-rs/1.6.4/integrations/object-storage/s3-like/)

No servidor, com as variáveis MinIO do ambiente dev e as dependências de `requirements-ingestion.txt` disponíveis:

```bash
.venv/bin/python -m ingestion.bronze_bootstrap --state-dir "$HOME/.local/state/conecta-bi/scrum119"
```

## Recorte e método

O grão é um `id` inteiro por contrato e um par textual `(ano, codigo)` por unidade gestora anual, com zeros à esquerda preservados. A coluna `payload_json` preserva o documento Raw. Os campos `_source_file`, `_batch_id` e `_inventory_id` ligam cada linha ao lote e ao inventário. O `_record_hash` é calculado sobre o JSON canônico. O `_observed_at` usa o fechamento da captura global da API ou a conclusão do manifesto original do cadastro. O `_loaded_at` registra o carregamento da Bronze.

A versão inicial de cada tabela é 0. A carga verifica os Parquet dos manifestos confirmados no inventário e relê a Delta para comparar todas as chaves, o conteúdo e a linhagem. Na reexecução da carga inicial, uma versão 0 existente passa pela mesma leitura de validação.

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| Contratos por `id` | 636.943 | 636.943 | 0 | 292 manifestos na tabela `contratos`, versão 0. |
| Cadastro por `(ano, codigo)` | 5.023 | 5.023 | 0 | Um manifesto na tabela `unidades`, versão 0. |
| Chaves ausentes, extras, duplicadas ou com divergência de conteúdo e linhagem | 0 | 0 | 0 | Leitura integral das duas tabelas e conferência com a Raw e seu inventário. |
| Testes automatizados locais e no servidor | 21 em cada ambiente | 21 em cada ambiente | 0 | Inclui reabertura da Delta versão 0 e preservação de códigos textuais. |

## Conclusão

O SCRUM-121 estabelece as chaves e os metadados e ensaia sua aplicação na carga inicial. O SCRUM-123 trata atualizações por MERGE e deve validar a precedência de uma observação mais recente diante da reexecução de um lote antigo. Compare com [[Matriz de reconciliação]].

## Aceite

Em 20/12/2026, DE - Jaime (Jaime Teixeira) aprovou explicitamente nesta conversa a migração para `s3://lake-dev/bronze/contratos/` e `s3://lake-dev/bronze/unidades/` e a sua validação. A releitura confirmou 636.943 contratos e 5.023 unidades, ambos na versão Delta 0. Os resultados da migração estão na [[Q-06 - Buckets e prefixos por ambiente]].
