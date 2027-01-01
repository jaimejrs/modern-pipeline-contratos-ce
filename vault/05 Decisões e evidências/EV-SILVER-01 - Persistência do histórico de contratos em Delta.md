---
id: "EV-SILVER-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2027-01-01"
ultimo_resumo: "Atualizou a orientação de exportação para a precisão de quatro casas do warehouse."
apoio_ia: "ChatGPT"
resumo: "A carga inicial, a correção e a repetição produziram versões Delta 0, 1 e 1. O componente recebe o snapshot de contratos e preserva versões encerradas."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-11 - Histórico e camada Gold]]"
  - "[[US-20 - Teste de reexecução e alteração]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
  - "Ensaios locais com dados fictícios em 26/12/2026. Código 06e1fb2 e testes e947d17."
---

# EV-SILVER-01 - Persistência do histórico de contratos em Delta

## Execução

A [função persistir_historico](../../ingestion/silver_delta.py) recebe as versões produzidas pelo dbt e devolve a versão Delta, a quantidade de inserções e a de encerramentos. A [suíte de regressão](../../tests/test_silver_delta.py) usa tabelas Delta temporárias e não exige credenciais. O fluxo de CI de ingestão já descobre os testes em `tests/test_*.py`.

Validação local em 26/12/2026 com Python 3.12, deltalake 1.6.6 e PyArrow 26.0.1. A prova de integração usou dbt-core 1.12.8, dbt-duckdb 1.11.1 e DuckDB 2.0.1 em ambiente separado. Todas as entradas desta nota são sintéticas. O ensaio anterior de Jaime com o script avulso no MinIO está na EV-DELTA-07 da branch de documentação.

## Recorte e método

O escritor usa os nomes de [snap_contratos](../../transform/silver_piloto/snapshots/snap_contratos.yml). O grão é uma versão por ISN e identificador SCD. Cada instrumento deve terminar em uma única versão aberta. O fim exclusivo de uma versão coincide com o início da próxima.

| Controle | Esperado | Observado | Diferença |
| --- | --- | --- | --- |
| Testes unitários do repositório | 42 passam | 42 passaram, sendo 11 do escritor | 0 falhas |
| Snapshot do piloto dbt exportado para Parquet e persistido em disco e em S3 simulado | v0 → v1 → v1 | v0 → v1 → v1 nos dois destinos | Nenhuma |
| Correção de um instrumento no teste unitário | 1 inserção e 1 encerramento | 1 inserção e 1 encerramento no mesmo commit | 0 |
| Reaplicação após uma segunda correção | A v2 permanece ativa | A v2 permaneceu ativa | 0 commits novos |
| Carga local reduzida a cinco campos com 636.943 ISNs fictícios | 636.943 inserções, repetição sem alteração, uma correção e nova repetição sem alteração | v0 → v0 → v1 → v1 | Nenhuma |

Para a prova com o projeto dbt, um instrumento passou de R$ 100,10 a R$ 100,11 e depois recebeu o mesmo valor. Em cada execução, a releitura da tabela Delta coincidiu com o conteúdo exportado do DuckDB. As provas de integração e de escala foram verificações locais complementares. Para reproduzir a suíte automatizada com as dependências de `requirements-ingestion.txt`, executar na raiz do projeto.

```sh
python -m unittest discover -s tests -p 'test_silver_delta.py' -v
```

## Como integrar

1. Executar os controles de qualidade e o snapshot. Exportar as versões do DuckDB em Parquet após a conclusão do lote. Manter `isn_sic` e `dbt_scd_id` em texto, `valor_contrato` em DECIMAL(20,4) e `dbt_valid_from` e `dbt_valid_to` como TIMESTAMP em UTC com precisão de microssegundos, sem sufixo de fuso. Preservar códigos e documentos como texto. A compatibilidade com DECIMAL(18,2) do piloto está em [[EV-SILVER-03 - Precisão monetária no histórico Delta]].
2. No ambiente de ingestão, enviar uma tabela Arrow com o histórico completo na primeira carga. Nas demais, enviar o snapshot ou somente os segmentos alterados. Para cada ISN corrigido incluir a versão que encerra e a que abre. Processar uma transição por ISN por vez. Ausências não excluem contratos.
3. Usar um único escritor por destino. Informar o identificador técnico do lote sem dados pessoais e a versão de origem da Bronze. Esses campos ficam nos metadados dos commits. Em caso de interrupção, reaplicar o mesmo lote antes de avançar. Um lote sem mudança não gera commit nem avança a referência de origem.
4. Reconciliar a quantidade de versões abertas, ISNs e valores por corte antes de liberar o consumo. Não somar versões encerradas à posição corrente.

Exemplo local para uma exportação já validada, com variáveis fornecidas pelo chamador.

```python
import pyarrow.parquet as pq
from ingestion.silver_delta import persistir_historico

resultado = persistir_historico(
    destino_silver,
    pq.ParquetFile(arquivo_snapshot).read(),
    id_lote=id_lote,
    versao_bronze=versao_bronze,
    criar=primeira_carga,
)
```

Para o MinIO, passar também `storage_options` do ambiente de execução. A criação exige autorização explícita pelo argumento `criar=True` e não sobrescreve uma tabela existente. O escritor recusa conteúdo divergente para um identificador já persistido, intervalos inconsistentes e alterações inéditas de uma versão Bronze anterior à gravada no último commit. Em caso de divergência de métricas após o commit, interromper o consumo e reconciliar antes de prosseguir.

## Conclusão

A prova cobre a escrita SCD2 em uma tabela e a reexecução serializada. O processo recebe o lote Arrow em memória e percorre a tabela de destino em blocos para validar as chaves afetadas. Uma entrada completa pode exigir memória proporcional ao histórico. A prova de escala com cinco campos não dimensiona o esquema integral.

Permanecem pendentes a execução do componente no MinIO do servidor, as permissões para o destino definitivo, a integração à DAG, a recuperação do estado dbt e a validação da Gold. A US-11 segue sujeita a revisão humana.
