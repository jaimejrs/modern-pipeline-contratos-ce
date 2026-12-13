---
id: "DIC"
tipo: "dicionario"
estado: "documentado"
resumo: "Dicionário inicial com nomes físicos documentados e campos de negócio a confirmar."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "tema/modelagem"
  - "tema/fontes"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
evidencias:
  - "[[EV-API-01]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Acrescentou destinos Delta e identificadores de rastreabilidade."
apoio_ia: "ChatGPT"
---

# Dicionário e mapeamento origem-destino

| Dado lógico | De → para | Tipo ou regra conhecida | O que validar |
| --- | --- | --- | --- |
| Identificador de contrato | API → Bronze → histórico → fato | `isn_sic` e `id` inteiros, 600 distintos cada | Estabilidade entre lotes, elegibilidade e versão da fato. |
| Código de órgão | API + S3 → Silver → `dim_orgaos` | `cod_orgao` e `cod_secretaria` com 8 caracteres. Gestora e concedente com 6. Preservar zeros | Domínio canônico, desempate e vínculo com o S3. |
| Chave substituta de órgão | Gold → fato / dimensão | `sk_orgao`; `-1` representa ausência de correspondência | Linha sentinela existente e relacionamentos válidos. |
| Descrição do órgão | S3 → dimensão → painel | Rótulo do cadastro canônico | Conflitos por código e versão aplicável. |
| Identificador de fornecedor | API → `dim_fornecedores` → fato | `plain_cpf_cnpj_financiador` em texto de 11 ou 14 dígitos, 375 distintos | Documento com mais de um código e tratamento de grafias/ausências entre lotes. |
| Valor contratado | API → coluna tipada → fato → medida | `valor_contrato` como string decimal, igual ao original em 600/600 | Definição de original ou atualizado, escala canônica e regra de versão. |
| Data analítica / fim de vigência | API → Silver → Gold → BI | `data_assinatura`, `data_inicio` e `data_publicacao_doe` são papéis distintos. `data_termino` pode diferir de `data_termino_original` | Papel analítico, sentinela, referência e limites de vigência. |
| Histórico | Silver Delta → posição elegível | ISN, identificador de versão, início técnico inclusivo, fim exclusivo ou aberto e lote | Uma versão aberta por ISN e intervalos sem sobreposição. |
| Publicação | Gold Delta → acesso SQL → Power BI | ID da publicação e mapa de versões por tabela no manifesto | As quatro tabelas devem refletir o mesmo corte validado. |
| Metadados técnicos | Ingestão → Bronze | `_loaded_at`, `_source_file`, `_batch_id`, `_record_hash` | Origem e preenchimento por lote. |

**Observado na amostra.** Os 71 campos, tipos JSON, nulos, vazios e sentinelas constam em [[EV-API-01#Inventário de campos e tipos]].

**Em aberto.** Destinos e conversões finais dependem da prova de chaves, da comparação com o S3 e das definições de indicadores.

**Teste ou decisão.** Aplicar os controles de [[EV-API-01#Deficiências, controles e responsáveis]] e publicar as regras aprovadas no `schema.yml` e no mapeamento do repositório. A publicação do dicionário e da linhagem em dbt Docs é o aceite de [[US-21 - Catálogo e linhagem dbt]]. [[Fonte - Contratos do Ceará Transparente]] · [[Fonte - Cadastro de órgãos no S3]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]]

O mapeamento lógico proposto está em [[DEC-MOD-01 - Modelo Silver e Gold]]. A especificação de persistência está em [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. Os nomes físicos de metadados do manifesto dependem da prova de conceito.
