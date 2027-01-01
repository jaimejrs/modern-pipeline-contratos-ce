---
id: "EV-CI-WH-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2027-01-01"
atualizado_por: "DE - Jaime"
atualizado_em: "2027-01-01"
ultimo_resumo: "Registrou os controles de regressão da Silver e o ensaio de aceitação em cópia isolada."
apoio_ia: "ChatGPT"
resumo: "Validação dbt e SQLFluff de transform/warehouse no CI com dados sintéticos."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis: ["DE - Jaime"]
fontes:
  - "[Revisão do PR 40](https://github.com/jaimejrs/modern-pipeline-contratos-ce/pull/40#pullrequestreview-6584303272)"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[Enunciado pesquisável|Caso da mentoria, p. 3, §6]]"
---

# EV-CI-WH-01 - Validação do warehouse com Bronze sintética

## Execução

Em 01/01/2027, entre 15h41 e 15h45 UTC, a Engenharia ensaiou localmente o validador de `2cd58b7` contra `transform/warehouse` do PR 40 em `8d333f7`. O ambiente usou Python 3.11, dbt Core 1.12.8, dbt-duckdb 1.11.1 e DuckDB 2.0.1. A base `71d2c78` ainda aguarda o projeto do warehouse. O workflow ativa as duas etapas quando o diretório contém arquivos.

## Recorte e método

Na raiz de uma cópia que contenha os modelos e o validador, instalar as dependências de `transform/silver_piloto/requirements-piloto.txt` e SQLFluff. Executar os comandos abaixo.

```bash
python scripts/validar_warehouse.py
sqlfluff lint --config transform/silver_piloto/.sqlfluff transform/warehouse/models transform/warehouse/tests
```

O script cria um DuckDB temporário com uma macro local para simular a leitura versionada. Executa dbt parse e seis builds. Um único ID representa um contrato elegível de 2025 com órgão e gestora válidos. Cada tentativa de regressão parte de uma cópia da v2. A consulta compara o histórico e a posição elegível. A leitura física Delta e a política do MinIO exigem validação no lake-dev.

| Cenário | Esperado | Observado em 8d333f7 | Resultado |
| --- | --- | --- | --- |
| Carga, correção e repetição | 100,0000 para 200,1234, com dois vínculos e histórico estável na repetição | Conforme | Passou |
| v2 altera só o financiador | B | A | Falhou |
| Reaplicar v0 | Preservar v2 | Alterou a posição | Falhou |
| v3 troca o ISN do mesmo ID | Preservar a posição até resolver a identidade | Alterou a posição | Falhou |
| Lint com as regras do piloto | Zero arquivos com violações | 21 arquivos | Falhou |

## Conclusão

O validador bloqueou as três regressões. Uma segunda cópia temporária incluiu o financiador no snapshot e simulou recusas explícitas por versão antiga e conflito de identidade. Essa cópia passou nos seis builds, considerando as recusas esperadas. Para uma recusa com código de saída 1, o validador reconhece respectivamente `VERSAO_BRONZE_ANTIGA` e `CONFLITO_ID_ISN` e confere a preservação do estado. Reavaliar a implementação de Dados no próximo commit e conferir os totais conforme a [[Matriz de reconciliação]].
