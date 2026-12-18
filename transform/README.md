# Gold sintética para o protótipo do Conecta BI

Este projeto `dbt-duckdb` cria quatro **seeds inteiramente fictícias** no esquema `main_gold_mock`: `mock_fct_contratos`, `mock_dim_orgao`, `mock_dim_fornecedor` e `mock_dim_tempo`. Não lê a API, o CSV do S3 ou a Raw. O prefixo `mock_` separa o protótipo da Gold real.

## Executar

No diretório `transform/`, com `dbt-duckdb` instalado:

```sh
dbt build --profiles-dir .
```

O arquivo local `target/gold_mock.duckdb` é gerado e não deve ser versionado. Os CSVs em `seeds/` também podem ser importados diretamente no Power BI como dados de teste. Para ver os nomes físicos criados, use `dbt ls --resource-type seed --output name --profiles-dir .`; por padrão, o esquema personalizado `gold_mock` é concatenado ao esquema `main`, resultando em `main_gold_mock`.

## Contrato para Felipe (BI)

| Tabela | Grão sintético | Uso |
| --- | --- | --- |
| `mock_fct_contratos` | Uma linha por `isn_sic` fictício, com uma versão corrente de exemplo | Valor contratado, contagem, data de assinatura e fim de vigência |
| `mock_dim_orgao` | Uma linha por `sk_orgao`; inclui `-1` | Ranking e categoria “Órgão Não Encontrado” |
| `mock_dim_fornecedor` | Uma linha por `sk_fornecedor` | Ranking de fornecedores |
| `mock_dim_tempo` | Uma linha por dia de assinatura presente na amostra | Série temporal por `ano_mes` |

Relacionamentos 1:N das dimensões para a fato pelas três chaves `sk_*`. Use `mock_dim_tempo[data]` como calendário da **data de assinatura do ensaio**. `data_fim_vigencia` serve para uma página própria, não como relacionamento ativo com a mesma dimensão. `cod_gestora` e `cod_orgao` são texto, mantendo zeros à esquerda. Use soma de `valor_contratado` e contagem distinta de `isn_sic`; não há métrica de pagamentos.

**Resultados esperados sem filtro:** 8 contratos; R$ 10.400,00 contratados; 2 contratos com `sk_orgao = -1`, no valor de R$ 1.300,00. Por órgão: Alfa R$ 4.700,00; Beta R$ 4.400,00; sem órgão R$ 1.300,00. Por fornecedor: A R$ 3.000,00 (3), B R$ 5.900,00 (3), C R$ 1.500,00 (2). Evolução por assinatura: junho/2024 R$ 1.000,00; junho/2025 R$ 2.000,00; novembro/2026 R$ 7.400,00. A janela ilustrativa **11/12/2026 a 10/01/2027**, inclusiva, encontra 3 contratos e R$ 5.400,00; D−1, D+31 e vigência nula ficam fora.

**Limite da simulação:** `isn_sic` é apenas uma hipótese de grão nesta amostra. A escolha da versão corrente, o join temporal do cadastro, a data analítica definitiva, a elegibilidade dos tipos e o período de vencimento seguem Q-02 a Q-05. Os registros são ficcionais; suas proporções e valores não derivam dos perfis EV-API-01/EV-S3-01. O recorte de fontes aprovado/proposto está em [escopo das fontes](../docs/escopo_fontes.md). O protótipo pode usar as seis perguntas do [catálogo](../vault/04%20BI%20e%20qualidade/Cat%C3%A1logo%20das%20seis%20perguntas.md), mas não deve apresentar esta amostra como produção.

A primeira carga real precisará de modelos Silver/Gold, regras de versão e junção validadas e conciliação com a Raw. Isso não é implementado por estas seeds.


## Piloto Silver com CSV e SCD2

A continuacao local da Silver esta em [silver_piloto/README.md](silver_piloto/README.md), com entrada CSV, verificacoes de qualidade e historico SCD2 [versoes observadas de cada instrumento]. Esse subprojeto tem configuracao e banco proprios.
