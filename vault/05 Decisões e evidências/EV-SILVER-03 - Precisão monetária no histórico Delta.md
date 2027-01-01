---
id: "EV-SILVER-03"
tipo: "evidencia"
estado: "aprovado"
criado_em: "2027-01-01"
atualizado_por: "DE - Jaime"
atualizado_em: "2027-01-01"
ultimo_resumo: "Registrou o aceite de DE - Jaime para a implementação e a validação local da precisão monetária."
apoio_ia: "ChatGPT"
resumo: "O escritor Delta preservou DECIMAL(20,4) no ensaio local com dados sintéticos e aceitou o esquema anterior do piloto."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis: ["DE - Jaime"]
fontes:
  - "[[EV-SILVER-01 - Persistência do histórico de contratos em Delta]]"
  - "[[Matriz de reconciliação]]"
  - "[Staging do PR 40](https://github.com/jaimejrs/modern-pipeline-contratos-ce/blob/8d333f7/transform/warehouse/models/staging/stg_contratos.sql)"
---

# EV-SILVER-03 - Precisão monetária no histórico Delta

## Execução

Em 01/01/2027, a revisão `92e0324` do [escritor](../../ingestion/silver_delta.py) passou nos 13 [testes locais](../../tests/test_silver_delta.py) com Python 3.11, PyArrow 26.0.1 e deltalake 1.6.6. O ensaio usou tabelas Delta temporárias e entradas sintéticas.

```bash
python -m unittest discover -s tests -p test_silver_delta.py -v
```

## Recorte e método

O teste compara as versões lidas do Delta com as linhas esperadas por identificador SCD, incluindo os valores decimais e as datas de validade. Em um ensaio complementar, o DuckDB 2.0.1 exportou para Parquet quatro versões sintéticas do snapshot do PR 40, com 36 colunas. A exportação substituiu o valor por 100,0001 nas versões encerradas e 200,1234 nas abertas. A conferência comparou todas as colunas após ordenar pelo identificador SCD.

| Controle | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Snapshot DuckDB → Parquet → Delta | 4 linhas com as 36 colunas | 4 linhas iguais | 0 divergências |
| Reaplicação desse snapshot | Delta v0 | v0, zero inserções e encerramentos | 0 commits |
| Correção no limite de 16 dígitos inteiros | De 9999999999999999,9999 para 9999999999999999,9998 | Ambas as versões exatas | 0,0000 |
| Outro ISN na mesma tabela | −0,0001 | −0,0001 | 0,0000 |
| Migração de tabela do piloto e novo MERGE | 100,10 → 100,1001 → 100,1002 | v0, v1 e v2 legíveis, outro ISN preservado | 0,0000 |
| Entrada com quinta casa ou ponto flutuante | Recusa antes do commit | Recusa e versão original preservada | 0 commits |

## Conclusão

A primeira mudança válida sobre uma tabela `DECIMAL(18,2)` regrava o histórico em blocos de até 32.768 linhas e aplica a alteração no mesmo commit. A migração requer espaço para a nova cópia dos arquivos. Repetir o lote sem mudanças mantém a versão anterior. Os lotes seguintes usam MERGE. A execução no MinIO fica pendente.

## Aceite de Engenharia

Em 01/01/2027, Jaime (DE - Jaime) aprovou explicitamente a implementação e a validação local descritas nesta evidência e autorizou a abertura do PR com acompanhamento do CI. O aceite foi registrado nesta sessão de trabalho com ChatGPT. A validação com dados reais no MinIO continua pendente. A DAG deve permanecer pausada e o Jira somente para consulta.
