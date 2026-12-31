---
id: "EV-SILVER-02"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-31"
atualizado_por: "DA - Renan"
atualizado_em: "2026-12-31"
ultimo_resumo: "Registrou a validação da Silver após aplicar trim à data de assinatura."
apoio_ia: "ChatGPT"
resumo: "Build da Silver em cópia do histórico com Bronze v1/v0, 35 testes aprovados e um alerta cadastral."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DA - Renan"
fontes:
  - "[[product_backlog_building|PBB, Sprint 2, US-10 e US-11]]"
  - "[[EV-SILVER-01 - Persistência do histórico de contratos em Delta]]"
  - "[[Matriz de reconciliação]]"
---

# EV-SILVER-02 - Validação da Silver em cópia do DuckDB

## Execução

Em 31/12/2026 às 02:56:14 UTC, o dbt Core 1.12.8 gerou o resumo de execução em desenvolvimento. A branch `feat/dados-silver-bronze` usou a base `71d2c78` e os arquivos locais de `transform/warehouse/` deste PR. O executor usou o perfil de exemplo e uma cópia temporária do DuckDB. Os hashes SHA-256 da cópia inicial e do banco original antes e depois do build coincidiram.

Comando no projeto temporário: `dbt build --vars '{"versao_contratos":1,"versao_unidades":0}'`. Fonte dos resultados abaixo: agregados de `run_results.json` e código de saída 0 em 28,95 s. A validação isolada anterior do perfil passou em `dbt debug` e `dbt parse`.

## Recorte e método

Bronze de contratos v1 e unidades v0. O staging preserva códigos textuais e usa `DECIMAL(20,4)`. Em `stg_contratos.sql`, a remoção de espaços precede a identificação do ano 0001 e a conversão da assinatura. Os sete casos sintéticos em DuckDB passaram, incluindo espaços, ano sentinela, data inválida, vazio e nulo.

Para a US-10, a view de rejeitados separa registros sem ISN, assinatura ou valor válido. Para a parte histórica da US-11, `snap_contratos.yml` acompanha 17 atributos por ISN antes da associação. A posição corrente usa a versão aberta. Os testes de reconciliação comparam linhas, ISNs distintos e soma contratada antes e depois dos vínculos por código e ano de assinatura, com cadastro deduplicado. O teste de órfãos compara os conjuntos por ISN, valor e indicadores de vínculo nos dois sentidos. Ver [[Matriz de reconciliação]].

| Métrica ou cenário | Esperado | Observado | Diferença | Interpretação |
| --- | ---: | ---: | ---: | --- |
| Modelos e snapshot executados | 11 | 11 | 0 | Dez modelos e um snapshot |
| Testes executados | 36 | 36 | 0 | 35 passaram e um gerou alerta |
| Erros | 0 | 0 | 0 | Nenhuma falha bloqueante |
| Grupos anuais com alerta | 5 | 5 | 0 | Mesmo número do build de 30/12, sem inferir quantidade de contratos |

## Conclusão

O build isolado reproduziu o resultado anterior. O teste `test_qualidade_associacoes_alerta` sinalizou cinco grupos por ano e cobertura. A equipe deve analisar os vínculos e códigos por grupo antes de definir limites. A revisão humana de Dados e a homologação permanecem pendentes.

A US-10 cita LPAD. O staging preserva zeros recebidos e valida o formato cadastral. A equipe deve confirmar o tratamento de códigos curtos com exemplos de origem. O escritor de [[EV-SILVER-01 - Persistência do histórico de contratos em Delta]] exige duas casas em `ingestion/silver_delta.py`, enquanto a Silver usa quatro. A compatibilidade requer ensaio separado. A publicação Delta, a Gold, a quarentena persistente e a ampliação do teste de conversões monetárias para nulo ficam fora desta evidência.
