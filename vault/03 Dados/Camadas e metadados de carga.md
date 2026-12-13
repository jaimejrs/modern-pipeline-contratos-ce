---
id: "CAM"
tipo: "arquitetura"
estado: "documentado"
resumo: "Contratos lógicos de Raw, Bronze, Silver e Gold e sua relação com stage e DW."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "area/dados"
  - "tema/medalhao"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Especificou tabelas Delta e metadados para rastrear as versões do lake."
apoio_ia: "ChatGPT"
---

# Camadas e metadados de carga

| Camada | Unidade e gravação previstas | Propriedade a verificar |
| --- | --- | --- |
| Raw | Extração fiel por fonte em Parquet comprimido (Snappy ou Zstd). Partição de extração `year=/month=/day=`, somente acréscimo. | Recuperar o lote de origem. Duas extrações podem conter o mesmo registro. |
| Bronze | Delta Table, campos de origem e metadados técnicos. `MERGE` por chave natural da entidade. | Uma reexecução da mesma entrada preserva os registros e os totais elegíveis. |
| Silver | Tabelas Delta por entidade e histórico SCD2 dos instrumentos. dbt + DuckDB para regras e testes. View para a população elegível. | Associação de órgão sem multiplicação. Separar histórico e população aplicável ao recorte. |
| Gold | Estrela em Delta com fato e dimensões de órgão, fornecedor e tempo. Um manifesto fixa as quatro versões para cada publicação. | Totais conciliados com a população de referência e órfãos preservados. |

A Raw é a memória de extrações. A Bronze é o ponto de comparação indicado pelo PBB para a primeira conciliação. Explicite sempre qual tabela e versão representam a stage no teste. ^comparacao-stage

## Metadados previstos na Bronze

| Campo | Pergunta que responde |
| --- | --- |
| `_loaded_at` | Quando a linha foi carregada? |
| `_source_file` | De qual arquivo ou extração ela veio? |
| `_batch_id` | A qual execução pertence? |
| `_record_hash` | O conteúdo usado para detectar alterações mudou? |

O documento de arquitetura ilustra caminhos por camada. O de infraestrutura especifica buckets por ambiente. Os nomes da tabela e dos caminhos a usar no código ficam em [[Q-02 - Grão, chaves e versão da fato]] e [[Q-06 - Buckets e prefixos por ambiente]]. [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [[infraestrutura_colaborativa_e_dataops|Infraestrutura e DataOps]] · [[US-16 - Primeira conciliação]]

## Da extração à publicação

Vincular cada lote Raw completo às versões Delta de entrada e saída. Guardar o identificador da publicação, o corte e o commit da transformação. A versão é local a cada tabela. O manifesto da Gold registra o conjunto, inclusive quando uma dimensão não mudou. As operações previstas por tabela estão em [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]].
