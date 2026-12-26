---
id: "EV-BR-07"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Vinculou a investigação dos rateios e das divergências por exercício à EV-BR-08."
apoio_ia: "ChatGPT"
resumo: "A junção preservou 199.791 ISNs e R$ 110.822.959.240,69. Houve 98.850 instrumentos fora da cobertura e 10.674 sem órgão em ano coberto."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-10 - Silver e cadastro de órgãos]]"
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Saída agregada de revisar_bronze_s3.py fornecida por Jaime em 26/12/2026."
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-MOD-02 - Associacao anual da Silver piloto]]"
  - "[[DEC-MOD-01 - Modelo Silver e Gold]]"
  - "[[Q-03 - Códigos e desempate do cadastro]]"
  - "[[Matriz de reconciliação]]"
---

# EV-BR-07 - Associação anual da Bronze e exceções

## Execução

Em 26/12/2026 às 15:19:34 UTC (12:19:34 em Fortaleza), Jaime executou `revisar_bronze_s3.py` no `airflow-scheduler` com DuckDB 2.0.1. O script leu `s3://lake-dev/bronze/contratos` v1 e `s3://lake-dev/bronze/unidades` v0. O resultado foi `JOIN_CONCILIADO_REVISAO_PENDENTE`. Esta evidência cobre um ensaio na Bronze. Falta verificar a saída materializada da Silver.

## Recorte e método

A leitura confirmou 636.943 IDs e ISNs distintos. O ensaio aplicou o recorte provisório da EV-BR-06 antes de associar os dados. O cadastro contém 5.023 pares únicos de ano e unidade gestora (UG), 670 pares distintos de ano e órgão, 101 códigos de UG com zero inicial e nenhuma chave inválida no teste de formato.

A partir do ano de assinatura, o script consultou separadamente a UG e o órgão. As chaves permaneceram textuais. A projeção de órgãos elimina a repetição do mesmo órgão em várias UGs do ano. A consulta abaixo resume os vínculos sobre as entradas já tipadas e validadas.

```sql
WITH orgaos AS (
    SELECT DISTINCT ano, orgao_ug AS orgao FROM ug_ano
)
SELECT count(*) AS linhas, count(DISTINCT b.isn) AS isns,
       sum(b.valor) AS valor_contratado,
       count(o.orgao) AS com_orgao, count(u.ug) AS com_ug,
       count(*) FILTER (WHERE b.orgao <> u.orgao_ug) AS pares_divergentes
FROM base b
LEFT JOIN ug_ano u ON b.ano = u.ano AND b.ug = u.ug
LEFT JOIN orgaos o ON b.ano = o.ano AND b.orgao = o.orgao
WHERE b.grupo = 'elegiveis';
```

| Métrica | Antes | Depois | Diferença |
| --- | ---: | ---: | ---: |
| Instrumentos elegíveis | 199.791 | 199.791 | 0 |
| ISNs distintos | 199.791 | 199.791 | 0 |
| Valor contratado (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |

### Resultado por instrumento

| Órgão da API | UG da API | Instrumentos | Valor contratado (R$) | Pares divergentes |
| --- | --- | ---: | ---: | ---: |
| Encontrado | Encontrada | 90.102 | 44.799.185.527,59 | 35 |
| Encontrado | Não encontrada | 165 | 309.447.036,55 | 0 |
| Não encontrado | Encontrada | 10.656 | 3.760.584.520,23 | 10.656 |
| Não encontrado | Não encontrada | 18 | 13.177.692,76 | 0 |
| Sem cobertura | Sem cobertura | 98.850 | 61.940.564.463,56 | 0 |

O órgão foi encontrado em 90.267 instrumentos. Em 165 deles faltou a UG. O vínculo de órgão permanece válido nesses casos. A UG foi encontrada em 100.758 instrumentos.

**Divergência do par** indica que o órgão da API difere do órgão associado à UG no CSV. Há 10.691 pares divergentes. Em 10.656 casos, o órgão da API não consta no exercício. Nos outros 35, ambos os códigos existem, mas o cadastro vincula a UG a outro órgão. Esses grupos já estão na tabela. Preservar os códigos da API, guardar a divergência separadamente e evitar substituir o órgão pelo da UG sem validação semântica.

### Cobertura do indicador de órgãos

Pelo desenho da DEC-MOD-01, a chave de órgão desconhecido alcançaria 109.524 instrumentos e R$ 65.714.326.676,55. Separar as causas na Silver e expor o motivo na Gold para o IND-06.

- **Sem cobertura temporal.** 98.850 instrumentos anteriores a 2022 e R$ 61.940.564.463,56. Não há exercício correspondente no CSV.
- **Sem órgão em ano coberto.** 10.674 de 100.941 instrumentos (10,57%) e R$ 3.773.762.212,99. São contagens de instrumentos, não de órgãos distintos. O script não apontou códigos de órgão ausentes ou malformados no recorte coberto.

| Ano | Elegíveis | Sem órgão | Taxa | Valor sem órgão (R$) | Sem UG |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022 | 15.311 | 856 | 5,59% | 561.965.446,59 | 63 |
| 2023 | 16.042 | 933 | 5,82% | 504.283.089,67 | 57 |
| 2024 | 16.456 | 1.320 | 8,02% | 989.446.840,17 | 63 |
| 2025 | 17.953 | 1.168 | 6,51% | 835.308.824,85 | 0 |
| 2026 | 35.179 | 6.397 | 18,18% | 882.758.011,71 | 0 |

Em 2026, todas as UGs foram encontradas. Os 6.397 instrumentos sem órgão representam 59,93% dos casos em ano coberto. Medir a concentração por código e tipo, especialmente nos rateios. A causa permanece em aberto. Para priorização por valor, 2024 apresentou o maior montante sem órgão.

### Exceções da EV-BR-06

- **Tipo.** Todos os 752 registros agrupados em `OUTROS_TIPOS` têm descrição `CONTRATO.SUBVENCAO`, de 2009 a 2026, com R$ 3.889.294.989,99. Manter a categoria identificada separadamente na Silver. A população conciliada exclui esse tipo. Avaliar escopo, validade e vínculos antes de qualquer inclusão na Gold.
- **Precisão.** Um contrato e uma despesa sem contrato de 2026 têm fração de centavo não nula. A despesa já estava fora do escopo. Preservar o valor de origem do contrato, com motivo de quarentena, até definir o tratamento. Não houve arredondamento ou imputação no ensaio.
- **Valores iguais a zero.** Os 228 casos seguem no recorte. São 172 rateios (131 vencidos e 41 em execução normal) e 56 contratos (32 vencidos, 16 concluídos, 4 em execução normal, 3 em outras situações e 1 rescindido). Investigar sem excluir automaticamente.

### Abertura das outras situações

As seis categorias abaixo já compõem o total elegível. Somam 9.233 instrumentos e R$ 14.168.225.946,26. A situação isolada não determina a janela de vencimento.

| Situação | Instrumentos | Valor contratado (R$) |
| --- | ---: | ---: |
| CONCLUÍDO COM DÍVIDA | 7.945 | 10.312.606.061,97 |
| AGUARDANDO PUBLICAÇÃO DO ADITIVO | 1.049 | 3.089.504.867,39 |
| RESCINDIDO COM DÍVIDA | 187 | 376.655.987,58 |
| PARALISADO COM DÍVIDA | 37 | 183.617.803,98 |
| PARALISADO | 13 | 205.673.025,34 |
| EM ALTERAÇÃO | 2 | 168.200,00 |

## Conclusão

O teste satisfez o critério de ausência de multiplicação no recorte da US-10. Para a implementação dbt, repetir as verificações sobre o mesmo corte e comparar também os conjuntos de ISNs. Testar em separado a falta de cobertura, a ausência de correspondência em ano coberto e os 35 pares com ambos os códigos válidos e vínculo divergente.

**Seguimento.** [[EV-BR-08 - Diagnóstico dos vínculos e dos rateios]] identificou 5.437 rateios entre os 6.397 casos de 2026 e separou o impacto financeiro por tipo sem alterar o recorte.

Revisão humana pendente sobre o significado dos códigos, a classificação de subvenções e o tratamento de precisão. Manter a referência da EV-BR-06 até decisão documentada. [[Q-02 - Grão, chaves e versão da fato]] · [[IND-06 - Contratos sem órgão correspondente]]
