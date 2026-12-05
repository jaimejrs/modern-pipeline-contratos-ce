---
id: "EV-API-01"
tipo: "evidencia"
estado: "documentado"
criado_em: "2026-12-04"
resumo: "Profiling de 600 registros da API de contratos. Paginação, 71 campos, chaves, datas e valores medidos em três janelas de assinatura."
aliases:
  - "Profiling da API de contratos"
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/fontes"
  - "tema/conciliacao"
  - "area/engenharia"
  - "area/dados"
historias:
  - "[[US-04 - Exploração da API e do S3]]"
  - "[[US-07 - Extração para Raw]]"
  - "[[US-08 - Bronze idempotente]]"
responsaveis:
  - "Codex (coleta e cálculo)"
fontes:
  - "[[Fonte - Contratos do Ceará Transparente]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[product_backlog_building]]"
  - "[[arquitetura_e_stack_tecnologica]]"
questoes:
  - "[[Q-01 - Escopo e acesso às fontes]]"
  - "[[Q-02 - Grão, chaves e versão da fato]]"
  - "[[Q-03 - Códigos e desempate do cadastro]]"
  - "[[Q-04 - Data da evolução temporal]]"
  - "[[Q-05 - Referência e janela de vencimento]]"
---

# Profiling da Fonte 1 · Contratos do Ceará Transparente

## Execução

**Observado na amostra.** Em **04/12/2026, das 17h51min05s às 17h51min45s** de Fortaleza (UTC−03), foram obtidas 15 respostas HTTP do recurso de contratos. Seis páginas formam o conjunto analítico de **600 registros de instrumentos**. Foram examinados três meses de assinatura e o exemplo publicado no OpenAPI 3.0.1, versão `v1`. Os 600 registros têm 71 chaves. Para o BI, a distinção mais importante é que 350 registros vieram sem número de contrato utilizável e 238 sem data válida de publicação no DOE.

A coleta usou GETs sequenciais em navegador, com observação das respostas HTTP. As conferências posteriores reutilizaram as mesmas respostas em cache. Somente esquema, contagens, estatísticas e hashes de conjuntos ou sequências foram retidos. Para repetir a coleta, entre na pasta do vault e execute `python "05 Decisões e evidências/Anexos/reproduzir_perfil_api.py"`. Para verificar apenas os cálculos, adicione `--self-test`. O roteiro equivalente usa Python 3.10+, biblioteca padrão, seis páginas de análise e limite de 15 chamadas de dados por execução. A leitura do Swagger é separada e o roteiro emite apenas agregados. [Roteiro de reprodução](Anexos/reproduzir_perfil_api.py) · [Swagger oficial](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/index.html) · [Especificação v1](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/v1/swagger.yaml)

**Em aberto.** Revisão pela Engenharia e por Análise de Dados. A amostra informa a exploração da API. A definição de escopo ainda exige o S3 e a mentoria. [[US-04 - Exploração da API e do S3#Critério de aceite principal]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]]

**Teste ou decisão.** Reexecutar os mesmos parâmetros na revisão, comparar os conjuntos de chaves e os hashes por página e registrar qualquer mudança com data. A fonte é mutável e a comparação entre execuções pode revelar revisões reais.

## Recorte e método

**Observado na amostra.** A unidade é uma linha de `data` no instante da leitura. Foram usadas as páginas 1 e 2 de cada mês, em ordem de retorno. A coluna “período efetivamente lido” refere-se às datas de assinatura das linhas, não ao mês inteiro.

| Janela de assinatura (início e fim enviados) | `total_records` informado | `total_pages` | Páginas analíticas | Registros | Período efetivamente lido |
| --- | ---: | ---: | --- | ---: | --- |
| A · 01/06/2024 a 30/06/2024 | 5.245 | 53 | 1 e 2 | 200 | 01 a 03/06/2024 |
| B · 01/06/2025 a 30/06/2025 | 4.193 | 42 | 1 e 2 | 200 | 01 a 03/06/2025 |
| C · 01/11/2026 a 30/11/2026 | 2.713 | 28 | 1 e 2 | 200 | 03 a 04/11/2026 |

As 15 consultas de dados seguiram esta ordem. Sem filtros, A1, B1, C1, A2, B2, C2, A54, detalhe por `isn_sic` de A1, A1 com tamanho 1, A1 com tamanho 101, A1 em ISO, A1 com apenas início, A1 com apenas fim e repetição de A1. O controle sem filtro leu apenas a página padrão. O detalhe, a repetição e os controles ficam fora dos denominadores. Grupos de datas e comparações usam o dia civil escrito no campo. Valores financeiros são tratados como decimais exatos. Mediana convencional e P95 pelo posto `ceil(0,95 × n)`, com nulos excluídos.

**Em aberto.** As páginas iniciais concentram os primeiros dias de cada mês. A amostra não permite estimar a prevalência na base histórica nem medir ausência de registros entre execuções.

**Teste ou decisão.** Para extrapolar, aprovar novo desenho estratificado com páginas do início, meio e fim, datas de diferentes períodos e a mesma política de privacidade. Em relatórios desta exploração, usar 600 como denominador e identificar métricas que excluem nulos.

## Matriz de validação

**Observado na amostra.**

| Métrica ou cenário | Esperado ou hipótese | Observado | Diferença e interpretação |
| --- | --- | --- | --- |
| Listagem sem datas | Determinar se os filtros são obrigatórios | HTTP 200 JSON, 100 linhas, 636.296 registros e 6.363 páginas informados, `current_page: null` | As datas podem ser omitidas juntas. Ler somente a primeira página do controle. |
| Janelas válidas, páginas 1 e 2 | Páginas distintas e coerentes com a assinatura | 100 linhas/página, três janelas multipágina. Nenhum `id` compartilhado dentro de cada par | Não houve duplicação nas fronteiras verificadas. |
| Página além do fim | Distinguir lista vazia de erro | A54 devolveu 200 JSON, `data: []`, `current_page: "54"`, `records_per_page: 0` e `total_pages: 53` | Fim normal detectável no corpo. |
| Consulta unitária | Identificar a chave do caminho e o envelope | 200, objeto direto com os mesmos 71 campos e valores da linha correspondente em A1 | Usar parser próprio para a resposta de detalhe. |
| Tamanho da página | Observar redução e limite superior | `records_per_page=1` e `=101` devolveram as mesmas 100 linhas de A1, na mesma ordem | Tamanho efetivo observado de 100. O parâmetro não consta da lista publicada. |
| ISO e intervalos incompletos | Distinguir filtro inválido de intervalo sem resultados | 3 respostas HTTP 200 `text/plain`. A página excedente devolveu JSON válido | O código 200 sozinho aceitaria falhas como sucesso. |
| Esquema publicado | Referência inicial de 62 campos | 59 chaves no exemplo YAML da operação e 71 em cada linha real | 12 chaves adicionais identificadas. A origem da contagem de 62 precisa ser reconciliada. |
| Número de contrato e valor | Testar aptidão para contagem e medida | 350 números ausentes. `valor_contrato` coincide com o original em 600 linhas e com o atualizado em 586 | Contagem por número e soma de versões dependem de regras explícitas. |

**Em aberto.** Limites formais de uso, estabilidade entre cargas e universo de instrumentos elegível no painel.

**Teste ou decisão.** Engenharia deve registrar o contrato de resposta e validar as fronteiras no extrator. BI e mentoria devem aprovar o universo elegível antes de fechar os indicadores. [[product_backlog_building|PBB, Sprint 1]] · [[Matriz de reconciliação]]

## Contrato HTTP e paginação

**Observado na amostra.** O recurso é `GET /transparencia/contratos/contratos`. O Swagger lista `page` como string, `data_assinatura_inicio` e `data_assinatura_fim` como `type: date`, com exemplos em `DD/MM/AAAA`. Nenhum dos três parâmetros da listagem vem marcado como obrigatório. Em `GET /transparencia/contratos/contratos/{isn_sic}`, `isn_sic` é inteiro e obrigatório no caminho. A combinação válida com datas usou ambas as pontas em formato brasileiro. Exemplo reproduzível abaixo. [Endpoint público](https://api-dados-abertos.cearatransparente.ce.gov.br/transparencia/contratos/contratos) · [Swagger v1](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/v1/swagger.yaml)

```text
?data_assinatura_inicio=01%2F06%2F2024&data_assinatura_fim=30%2F06%2F2024&page=1
```

A lista contém `data` e `sumary`, com essa grafia. Dentro de `sumary`, `current_page` foi texto quando informado e nulo no controle sem `page`. Os campos `records_per_page`, `total_pages` e `total_records` foram números. `descriaco_edital` é a grafia física no registro. Preservar esses nomes na leitura e documentar aliases na Silver.

Nas 15 respostas, a latência HTTP observada foi **mínimo 199 ms, mediana 632 ms, P95 e máximo 1.232 ms**. Houve 15 respostas 200, nenhuma 429 e nenhum cabeçalho explícito de rate limit ou `Retry-After` observado. A listagem trouxe `Content-Type: application/json; charset=utf-8` e `Cache-Control: max-age=0, private, must-revalidate`. Também expôs `ETag`, `Date`, `X-Runtime`, `X-Request-Id` e `X-Envoy-Upstream-Service-Time`. Os três controles inválidos trouxeram `text/plain; charset=utf-8`. A latência é da leitura HTTP, não de carga no dlt.

**Em aberto.** Teto contratual, cotas, ordenação garantida, consistência entre páginas em uma coleção mutável, cenários de timeout/429/5xx e autenticação de eventuais serviços diferentes continuam sem confirmação. O Swagger não anuncia filtros nem ordenação por alteração.

**Teste ou decisão.** Obter a política de consumo do mantenedor. Testar 429, `Retry-After`, 5xx, 200 textual, limite do corpo e timeout com respostas simuladas. Em produção, usar limite de páginas, validar mídia e envelope, repetir apenas falhas transitórias com atraso progressivo e nunca avançar o checkpoint após falha. [[US-07 - Extração para Raw]]

## Ordem e repetibilidade

**Observado na amostra.** Os pares de páginas tinham zero `id` em comum e a assinatura em dia civil não retrocedeu. A sequência não era crescente por `id` nem por `isn_sic`. Quantidades abaixo contam pares adjacentes descendentes nas 200 linhas de cada janela. Os hashes são SHA-256 da sequência de `id` em texto separada por LF, sem LF final. Permitem conferir a ordem sem publicar identificadores.

| Janela | Descidas de `id` / `isn_sic` | SHA-256 da página 1 | SHA-256 da página 2 |
| --- | ---: | --- | --- |
| A | 95 / 85 | `9ec03544988301e23af8d501540f5599077d0ffa88f66ca77ca00fbe73e05a31` | `c434f677edab7811f8cda61070a8a64ae63657836c477997da8b8bd5f161e074` |
| B | 90 / 75 | `727cade4eea2539ef7bddb0f8501f62561d8a137e24e742be66ef7197d4bb6c3` | `9d8b7193160ae69c917d3cb4186ab9f323e592be7241c878b0e46f27b12e0662` |
| C | 88 / 91 | `0b050629b59e67090ee1eadddae160611f6ab12618ba09bfc0f3d381898ff35f` | `16612aca0c5a281360165013a7fb794b1002f8dacd47ea2c735402bc9aae94c8` |

**Em aberto.** A repetição de A1 na mesma coleta preservou a ordem. O desempate de instrumentos com a mesma assinatura e a estabilidade entre dias permanecem indeterminados.

**Teste ou decisão.** Repetir janelas fechadas em datas distintas. Comparar hashes de páginas, conjuntos de chaves, duplicatas e totais. Usar reprocessamento com chave de negócio e quarentena de divergências antes de confiar na paginação como checkpoint.

## Inventário de campos e tipos

**Observado na amostra.** As 71 chaves estavam presentes em todas as 600 linhas. O inventário distingue chave ausente, `null` JSON, string vazia após `trim` e sentinela textual. Nulo e vazio são apresentados separadamente com denominador 600. “Somente null” indica que o tipo de um futuro valor preenchido é desconhecido. Nos inteiros observados, o tipo JSON é `number`. As datas são `string` no transporte.

O exemplo `exemplo1.value` do GET de listagem no `swagger.yaml` continha **59 chaves de registro**. Todas apareceram nas linhas. As 12 linhas marcadas “não” abaixo são as adicionais. As chaves externas `data` e `sumary` e os quatro metadados de paginação estão fora dessa contagem. A especificação apresenta um exemplo, sem um esquema enumerando propriedades obrigatórias da resposta. SHA-256 dos nomes ordenados por ordem lexicográfica, unidos por LF, sem LF final. O exemplo gerou `a5399e5cbb4d5e41d2da11698216b4e20ad7299fc396e4de69f9e4cc287b6349`, amostra `a41844984c5d7001c7804d021af144cbda4cea8baf6cf960ae1c74b37453e3a0`. [OpenAPI v1](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/v1/swagger.yaml)

O exemplo YAML usa `nil` em dez posições. A comparação por literal, sem distinção de caixa e após aparar espaços, encontrou **zero strings `nil`** nos 600 registros. `Sem Íntegra` e o ano 0001 aparecem no corpo real. Ausência de URL, valor monetário zero e booleano falso têm significados distintos.


**Identificadores do instrumento**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `id` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |
| `isn_sic` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |
| `sequential` | number (inteiro) | 0 (0%) | 0 (0%) | — | não |
| `num_contrato` | string | 349 (58,2%) | 1 (0,2%) | — | sim |
| `plain_num_contrato` | string | 350 (58,3%) | 0 (0%) | — | sim |
| `num_spu` | string | 0 (0%) | 1 (0,2%) | — | sim |
| `num_spu_licitacao` | string | 1 (0,2%) | 0 (0%) | — | sim |
| `num_certidao` | string | 1 (0,2%) | 0 (0%) | — | sim |
| `cod_plano_trabalho` | somente null | 600 (100%) | 0 (0%) | — | sim |

**Órgãos e partes**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `cod_orgao` | string | 0 (0%) | 0 (0%) | — | sim |
| `cod_secretaria` | string | 0 (0%) | 0 (0%) | — | sim |
| `cod_gestora` | string | 0 (0%) | 0 (0%) | — | sim |
| `cod_concedente` | string | 0 (0%) | 0 (0%) | — | sim |
| `isn_entidade` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |
| `isn_parte_origem` | string | 2 (0,3%) | 0 (0%) | — | sim |
| `isn_parte_destino` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |

**Fornecedor e responsáveis**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `cod_financiador` | string | 0 (0%) | 0 (0%) | — | sim |
| `cod_financiador_including_zeroes` | string | 0 (0%) | 0 (0%) | — | sim |
| `cpf_cnpj_financiador` | string | 0 (0%) | 0 (0%) | — | sim |
| `plain_cpf_cnpj_financiador` | string | 0 (0%) | 0 (0%) | — | sim |
| `descricao_nome_credor` | string | 0 (0%) | 0 (0%) | — | sim |
| `gestor_contrato` | string | 349 (58,2%) | 1 (0,2%) | — | sim |
| `nome_fiscal` | string | 399 (66,5%) | 1 (0,2%) | — | não |

**Classificação, objeto e documentação**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `contract_type` | string | 0 (0%) | 0 (0%) | — | sim |
| `flg_tipo` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |
| `descricao_tipo` | string | 0 (0%) | 0 (0%) | — | sim |
| `descricao_modalidade` | string | 0 (0%) | 0 (0%) | — | sim |
| `isn_modalidade` | number (inteiro) | 0 (0%) | 0 (0%) | — | sim |
| `descricao_situacao` | string | 0 (0%) | 0 (0%) | — | sim |
| `tipo_objeto` | string | 0 (0%) | 0 (0%) | — | sim |
| `descricao_objeto` | string | 0 (0%) | 0 (0%) | — | sim |
| `descricao_justificativa` | string | 0 (0%) | 0 (0%) | — | sim |
| `descriaco_edital` | string | 0 (0%) | 2 (0,3%) | — | sim |
| `descricao_url` | string | 0 (0%) | 0 (0%) | `Sem Íntegra` × 202 | sim |
| `descricao_url_ddisp` | string | 0 (0%) | 1 (0,2%) | — | sim |
| `descricao_url_inexg` | string | 2 (0,3%) | 0 (0%) | — | sim |
| `descricao_url_pltrb` | string | 2 (0,3%) | 0 (0%) | — | sim |
| `categoria` | string | 94 (15,7%) | 0 (0%) | — | não |
| `law` | string | 478 (79,7%) | 0 (0%) | — | não |
| `emenda_parlamentar` | string | 553 (92,2%) | 0 (0%) | — | não |
| `ano_emenda_parlamentar` | somente null | 600 (100%) | 0 (0%) | — | não |
| `codigo_emenda_parlamentar` | somente null | 600 (100%) | 0 (0%) | — | não |

**Valores financeiros**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `valor_contrato` | string | 0 (0%) | 0 (0%) | — | sim |
| `valor_original_concedente` | string | 0 (0%) | 0 (0%) | — | sim |
| `valor_atualizado_concedente` | string | 0 (0%) | 0 (0%) | — | sim |
| `valor_original_contrapartida` | string | 0 (0%) | 0 (0%) | — | sim |
| `valor_atualizado_contrapartida` | string | 0 (0%) | 0 (0%) | — | sim |
| `valor_can_rstpg` | string | 0 (0%) | 0 (0%) | — | sim |
| `calculated_valor_aditivo` | string | 1 (0,2%) | 0 (0%) | — | sim |
| `calculated_valor_ajuste` | string | 1 (0,2%) | 0 (0%) | — | sim |
| `calculated_valor_empenhado` | string | 1 (0,2%) | 0 (0%) | — | sim |
| `calculated_valor_pago` | string | 1 (0,2%) | 0 (0%) | — | sim |

**Datas de negócio e vigência**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `data_assinatura` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_inicio` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_publicacao_doe` | string | 34 (5,7%) | 0 (0%) | `0001-01-01` × 204 | sim |
| `data_publicacao_portal` | string | 39 (6,5%) | 0 (0%) | `0001-01-01` × 163 | sim |
| `data_termino_original` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_termino` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_rescisao` | string | 599 (99,8%) | 0 (0%) | — | sim |
| `inicio_execucao` | somente null | 600 (100%) | 0 (0%) | — | não |
| `fim_execucao` | somente null | 600 (100%) | 0 (0%) | — | não |
| `data_finalizacao_prestacao_contas` | string | 213 (35,5%) | 0 (0%) | `0001-01-01` × 387 | não |

**Auditoria, processamento e flags**

| Campo físico | Tipo JSON preenchido | Nulos · n (%) | Vazios · n (%) | Sentinela observada | No exemplo YAML |
| --- | --- | ---: | ---: | --- | --- |
| `created_at` | string | 0 (0%) | 0 (0%) | — | sim |
| `updated_at` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_processamento` | string | 0 (0%) | 0 (0%) | — | sim |
| `data_auditoria` | string | 0 (0%) | 0 (0%) | `0001-01-01` × 2 | sim |
| `accountability_status` | somente null | 600 (100%) | 0 (0%) | — | sim |
| `confidential` | boolean | 2 (0,3%) | 0 (0%) | — | sim |
| `emergency` | boolean | 0 (0%) | 0 (0%) | — | não |
| `infringement_status` | number (inteiro) | 2 (0,3%) | 0 (0%) | — | sim |
| `has_non_profit_transfer` | boolean | 598 (99,7%) | 0 (0%) | — | não |

**Em aberto.** A contagem inicial de 62 pode corresponder a outra versão ou convenção de contagem. Campos totalmente nulos e chaves de outros períodos continuam sem tipo empírico confirmado.

**Teste ou decisão.** Solicitar o arquivo que embasou os 62 campos e comparar as chaves da mesma operação e nível. Versionar a assinatura do esquema, alertar sobre novas chaves ou troca de tipo e testar nulos e sentinelas por coluna. Guardar o literal físico na origem e documentar a transformação no [[Dicionário e mapeamento origem-destino]].

## Categorias e domínios

**Observado na amostra.** Cardinalidade é o número de valores distintos preenchidos. As frequências usam os literais originais com suas grafias, inclusive caixa e pontuação. O denominador é 600 em cada linha.

| Campo | Distintos | Nulos | Frequência por valor preenchido (n) |
| --- | ---: | ---: | --- |
| `contract_type` | 1 | 0 | contrato 600 |
| `flg_tipo` | 2 | 0 | 51 (559), 52 (41) |
| `descricao_tipo` | 4 | 0 | CONTRATO 250, DESPESA.SEM.INSTRUMENTO.CONTRATUAL 237, CONTRATO DE RATEIO 112, DESPESA SEM CONTRATO 1 |
| `descricao_modalidade` | 9 | 0 | PREGÃO ELETRÔNICO 264, DISPENSA 256, INEXIGIBILIDADE 65, PREGÃO 9, CONCORRÊNCIA 2, GESTÃO 1, CONCURSO 1, DEFINIDA POR ORGANISMO FINANCIADOR 1, SEM MODALIDADE 1 |
| `descricao_situacao` | 4 | 0 | VENCIDO 373, EM EXECUÇÃO - NORMAL 224, VIGENTE 2, RESCINDIDO 1 |
| `tipo_objeto` | 14 | 0 | Outros 479, Gêneros Alimentícios 64, Material de Limpeza 24, Material de Expediente 10, Peças, Acessórios e Manutenção de Veículos 6, Aquisição de Móveis, Máquinas e Equipamentos (Matl Permanente) 5, Locação/Terceirização de Mão-de-obra 4, Locação de Veículos e Aeronaves 2. Seis domínios com uma ocorrência cada estão abaixo. |
| `infringement_status` | 1 | 2 | 0 (598) |
| `confidential` | 1 | 2 | false 598 |
| `emergency` | 2 | 0 | false 590, true 10 |
| `law` | 4 | 478 | `14133` (119), `8666` (1), `12781` (1), `13303` (1). Todos são strings. |
| `categoria` | 9 | 94 | Compras 367, Serviços 121, Obras 9, Informática (TIC) 3, Cessão 2, Mão de Obra 1, Serviços de Saúde 1, INFORMÁTICA (TIC) 1, MÃO DE OBRA 1 |
| `isn_modalidade` | 5 | 0 | 0 (595), 51 (2), 5 (1), 9 (1), 13 (1) |
| `has_non_profit_transfer` | 1 | 598 | true 2 |
| `accountability_status` | 0 | 600 | Nenhum valor preenchido |

Os seis valores unitários de `tipo_objeto` foram `Locação de Móveis, Máquinas e Equipamentos`, `Água e Esgoto`, `Aquisição de Equipamentos e Material de Informática`, `SOFTWARES - LICENÇAS`, `Obras e Serviços de Engenharia` e `PRESTAÇÃO DE SERVIÇOS POR PESSOAS JURÍDICAS (LIMPEZA E HIGIENE, VIGILÂNCIA OSTENSIVA E OUTROS)`.

**Em aberto.** Significado de `flg_tipo` 51/52 e de `infringement_status` zero, cobertura futura de tipos e se rateios e despesas sem instrumento entram na população chamada “contratos”. A categoria `Outros` concentra 479/600 e limita a granularidade analítica.

**Teste ou decisão.** Validar o dicionário de códigos e a política de elegibilidade com o time. Na Silver, guardar rótulo original e padronizado e testar variantes de caixa. Adotar `accepted_values` como alerta de domínio novo até existir domínio oficial. Preservar o estado desconhecido de flags opcionais.

## Valores financeiros e conciliação

**Observado na amostra.** As dez colunas monetárias vieram como strings decimais nos 5.996 valores preenchidos. Houve 5.330 representações com uma casa e 666 com duas, com ponto decimal. Todas puderam ser convertidas em centavos. A tabela usa formatação brasileira e exclui apenas nulos das estatísticas de posição.

| Campo | n válido | Mínimo | Mediana | P95 | Máximo | Zeros | Negativos | Nulos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `valor_contrato` | 600 | 30,00 | 7.025,70 | 1.154.550,00 | 17.635.050,00 | 0 | 0 | 0 |
| `valor_original_concedente` | 600 | 30,00 | 7.025,70 | 1.154.550,00 | 17.635.050,00 | 0 | 0 | 0 |
| `valor_atualizado_concedente` | 600 | 30,00 | 7.025,70 | 1.168.632,00 | 39.651.374,48 | 0 | 0 | 0 |
| `valor_original_contrapartida` | 600 | 0,00 | 0,00 | 0,00 | 0,00 | 600 | 0 | 0 |
| `valor_atualizado_contrapartida` | 600 | 0,00 | 0,00 | 0,00 | 0,00 | 600 | 0 | 0 |
| `calculated_valor_aditivo` | 599 | 0,00 | 0,00 | 0,00 | 600.000,00 | 593 | 0 | 1 |
| `calculated_valor_ajuste` | 599 | 0,00 | 0,00 | 0,00 | 1.500.858,15 | 597 | 0 | 1 |
| `calculated_valor_empenhado` | 599 | 0,00 | 4.392,00 | 409.935,00 | 36.286.635,40 | 44 | 0 | 1 |
| `calculated_valor_pago` | 599 | 0,00 | 1.175,00 | 107.604,34 | 36.286.635,40 | 178 | 0 | 1 |
| `valor_can_rstpg` | 600 | 0,00 | 0,00 | 0,00 | 455.468,18 | 583 | 0 | 0 |

| Comparação linha a linha | Esquerda menor | Iguais | Esquerda maior | Incomparáveis |
| --- | ---: | ---: | ---: | ---: |
| Contratado × original do concedente | 0 | 600 | 0 | 0 |
| Atualizado do concedente × original | 0 | 586 | 14 | 0 |
| Atualizado × (original + aditivo + ajuste) | 0 | 592 | 7 | 1 |
| Contrapartida atualizada × original | 0 | 600 | 0 | 0 |
| Pago calculado × empenhado calculado | 158 | 440 | 1 | 1 |
| Pago calculado × contratado | 225 | 363 | 11 | 1 |
| Empenhado calculado × contratado | 117 | 471 | 11 | 1 |

**Em aberto.** Aditivos e ajustes observados não explicam sete diferenças comparáveis. A periodicidade e a metodologia dos valores calculados continuam sem validação. A regra do Caso exige distinguir valor contratado de pago e fundamentar pagamento em fonte própria. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]

**Teste ou decisão.** Para [[IND-01 - Valor total contratado]], aprovar entre contratação original e posição atualizada e reconciliar a soma em uma única versão elegível por instrumento. Para [[IND-02 - Concentração por órgão]] e [[IND-03 - Contratos e valores por fornecedor]], conservar essa mesma base e testar que a soma e a contagem sobrevivem às junções. Para [[IND-04 - Evolução temporal]], manter a medida e aprovar o papel da data. Manter empenho e pagamento identificados como atributos calculados da fonte. Investigar divergências como alertas e exigir fonte de pagamentos conciliada antes de divulgar desembolso. [[Matriz de reconciliação]]

## Identidade do contrato e grão

**Observado na amostra.** As comparações de identificadores usam texto aparado, mantendo zeros. Os pares ignoram linhas em que uma das partes é nula ou vazia.

| Campo | Preenchidos / 600 | Distintos | Relação com `isn_sic` |
| --- | ---: | ---: | --- |
| `id` | 600 | 600 | 1:1 nas duas direções |
| `isn_sic` | 600 | 600 | Chave candidata consultável no endpoint unitário |
| `num_contrato` | 250 | 175 | 33 números apontam para múltiplos ISNs, até 9 por número |
| `plain_num_contrato` | 250 | 175 | Mesmo padrão. Relação 1:1 com o número formatado entre os 250 preenchidos |
| `num_spu` | 599 | 529 | 24 SPUs associados a múltiplos ISNs, até 36 por SPU |

`id` e `isn_sic` identificaram uma única linha cada. Cada ISN possuía no máximo um número de contrato, um número normalizado e um SPU na amostra. No sentido inverso, número e SPU apresentam relações 1:N. Entre os 250 pares número/SPU válidos, 33 dos 175 números corresponderam a mais de um SPU e 10 dos 199 SPUs a mais de um número. O mesmo vale para `plain_num_contrato`. Havia 114 números preenchidos com zero inicial.

Todos os 250 registros com `descricao_tipo = CONTRATO` tinham número utilizável. Os outros 350 se dividiam em 237 despesas sem instrumento, 112 contratos de rateio e uma despesa sem contrato. Contar `num_contrato` omite os 350, inclusive os 112 rateios. Usar `distinct num_contrato` reduz os 250 restantes a 175.

**Em aberto.** Estabilidade de `isn_sic` e `id` após correções ou republicações, diferença entre instrumento e versão na fato e inclusão dos tipos de despesa e rateio no KPI. [[Q-02 - Grão, chaves e versão da fato]]

**Teste ou decisão.** Reobservar o mesmo ISN em dois lotes, confrontar `id`, hash de conteúdo e versão, e testar reexecução sem duplicatas. Na visão corrente, testar `unique` e `not_null` para a chave aprovada. No histórico, testar uma só versão vigente por chave e ausência de sobreposição. Aprovar o universo e o grão com BI antes de usar `count(distinct isn_sic)`. [[US-05 - Grão e modelo dimensional]] · [[arquitetura_e_stack_tecnologica|Arquitetura]]

## Códigos de órgão e associação ao S3

**Observado na amostra.** Os cinco campos estavam preenchidos nas 600 linhas. As contagens de zeros iniciais referem-se às linhas. Para `isn_entidade` a largura é a da representação decimal do número recebido.

| Campo | Tipo JSON | Largura → frequência | Distintos | Começam por zero |
| --- | --- | --- | ---: | ---: |
| `cod_orgao` | string | 8 → 600 | 53 | 6 |
| `cod_secretaria` | string | 8 → 600 | 23 | 6 |
| `cod_gestora` | string | 6 → 600 | 53 | 9 |
| `cod_concedente` | string | 6 → 600 | 209 | 9 |
| `isn_entidade` | number | 2 → 3, 3 → 107, 4 → 490 | 53 | Não observável antes da serialização numérica |

| Par A / B | A com mais de um B (máx. B) | B com mais de um A (máx. A) | Linhas com A = B como texto |
| --- | ---: | ---: | ---: |
| órgão / secretaria | 0 (1) | 8 (13) | 353 |
| órgão / gestora | 0 (1) | 0 (1) | 0 |
| órgão / concedente | 3 (157) | 3 (2) | 0 |
| órgão / entidade | 0 (1) | 0 (1) | 0 |
| secretaria / gestora | 8 (13) | 0 (1) | 0 |
| secretaria / concedente | 9 (157) | 0 (1) | 0 |
| secretaria / entidade | 8 (13) | 0 (1) | 0 |
| gestora / concedente | 3 (157) | 3 (2) | 267 |
| gestora / entidade | 0 (1) | 0 (1) | 0 |
| concedente / entidade | 3 (2) | 3 (157) | 0 |

Cada órgão apontou para uma secretaria. Os dois primeiros caracteres coincidiram em 600/600 e a igualdade integral ocorreu em 353/600. Nenhum prefixo de seis caracteres de `cod_orgao` coincidiu com `cod_gestora`. A relação 1:1 entre órgão, gestora e entidade é empírica e os seus valores identificam domínios diferentes.

**Em aberto.** Nome, largura e versão do código canônico no S3, duplicação no cadastro e taxa de órfãos. `cod_orgao` é candidato para um cadastro de oito caracteres. `cod_gestora` é candidato distinto se a documentação do S3 identificar unidades gestoras de seis caracteres. [[Q-03 - Códigos e desempate do cadastro]]

**Teste ou decisão.** Ler metadados e amostra aprovada do S3, comparar cada candidato com a chave do mesmo domínio, mantendo texto e zeros. Medir cobertura, órfãos, colisões, multiplicação de linhas e soma antes/depois do join. Aprovar desempate por versão da dimensão. Manter órfãos com `sk_orgao = -1`. [[Fonte - Cadastro de órgãos no S3]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]]

## Fornecedor e identificação do credor

**Observado na amostra.** Os cinco campos estavam preenchidos nas 600 linhas. Contagens de documento e nome foram calculadas em memória. Os exemplos abaixo são quantitativos e não identificam fornecedores ou pessoas.

| Campo | Distintos | Formato e relação |
| --- | ---: | --- |
| `cod_financiador` | 376 | Comprimentos de 3, 4, 5, 6, 7, 11, 13 e 14 caracteres. Nenhum zero inicial. |
| `cod_financiador_including_zeroes` | 376 | 581 com 8 posições e zero inicial, 19 com comprimentos maiores (1 de 11, 1 de 13, 17 de 14). Equivale a preencher à esquerda até **no mínimo** 8 posições nas 600 linhas. |
| `cpf_cnpj_financiador` | 375 | 20 com pontuação de CPF, 578 com pontuação de CNPJ, 2 sequências de 14 dígitos sem pontuação. Nenhum sinal de ocultação por `*` ou `X`. |
| `plain_cpf_cnpj_financiador` | 375 | 20 strings de 11 dígitos e 580 de 14. Em 600/600 equivale a remover a pontuação do campo anterior. Houve 142 documentos com zero inicial. |
| `descricao_nome_credor` | 375 | Cada documento esteve associado a uma grafia após aparar espaços, e cada grafia a um documento. |

Um documento esteve associado a dois códigos de financiador. Cada código apontou para um único documento. As relações foram idênticas com e sem preenchimento dos códigos. Não se detectou documento com múltiplas grafias de credor entre os 375 distintos. A pontuação de apresentação mantém visíveis os dígitos e exige tratamento de dado pessoal.

**Em aberto.** Variações de grafia no histórico, reaproveitamento de códigos, validade dos dígitos verificadores e regra de identidade para fornecedor sem documento. [[IND-03 - Contratos e valores por fornecedor]]

**Teste ou decisão.** Na Silver com acesso restrito, guardar documento como texto, validar largura/dígitos e produzir contagem de colisões por lote. Preservar aliases de código e tratar nome como atributo descritivo. Testar unicidade da chave de fornecedor e invariância da soma no join. Para relatórios de QA, usar apenas contagens ou dados sintéticos. [[Dicionário e mapeamento origem-destino]]

## Linha do tempo e vigência

**Observado na amostra.** A comparação usa o dia civil informado na origem. `null` e ano 0001 foram excluídos de ambos os lados de cada teste. A leitura de data de negócio pelo dia local evita deslocá-la após conversão de fuso.

| Comparação | Esquerda anterior | Mesmo dia | Esquerda posterior | Incomparáveis |
| --- | ---: | ---: | ---: | ---: |
| Início × assinatura | 0 | 446 | 154 | 0 |
| Publicação no DOE × assinatura | 0 | 112 | 250 | 238 |
| Publicação no DOE × início | 1 | 263 | 98 | 238 |
| Término original × início | 0 | 0 | 600 | 0 |
| Término atual × início | 0 | 0 | 600 | 0 |
| Término atual × término original | 1 | 582 | 17 | 0 |
| Rescisão × assinatura | 0 | 0 | 1 | 599 |
| Rescisão × início | 0 | 0 | 1 | 599 |
| Rescisão × término atual | 0 | 1 | 0 | 599 |

Os 238 DOE sem dia utilizável são 34 nulos e 204 datas sentinela (39,7%). A data de publicação no portal tinha 39 nulos e 163 sentinelas. O único registro com data de rescisão tinha situação `RESCINDIDO` e sua rescisão coincidiu com o término atual. O término atual superou o original em 17 registros e foi antecipado em um.

**Em aberto.** Data analítica para evolução (assinatura, início ou publicação), tratamento do DOE ausente, data de referência da consulta de vigência, número de dias e inclusividade da janela. [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]]

**Teste ou decisão.** Para Q-04, comparar contagens e valores agrupados por mês de assinatura, início e publicação, com categoria explícita de data ausente. Aprovar o papel temporal no BI. Para Q-05, ensaiar fim ontem, na referência, no limite superior e no dia seguinte, além de rescisão, prorrogação, antecipação e ausência. Usar o término vigente da versão elegível e documentar tratamento dos rescindidos. [[IND-04 - Evolução temporal]] · [[IND-05 - Contratos próximos do vencimento]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]

## Incremental e operação com 8 GB

**Observado na amostra.** `created_at`, `updated_at` e `data_processamento` estavam preenchidos como strings de timestamp com fuso em 600/600. Comparando o dia local, `updated_at` foi posterior a `created_at` em 590 linhas e coincidiu em 10. Foi posterior a `data_processamento` em 578 e coincidiu em 22. Os 400 registros assinados em junho de 2024 e de 2025 tinham atualização em 2026. Entre 600 linhas houve 551 valores distintos de `updated_at`. Um timestamp sozinho pode empatar.

| Janela de assinatura | Faixa de `created_at` | Faixa de `updated_at` | Faixa de `data_processamento` |
| --- | --- | --- | --- |
| A | 02/06/2024 a 11/02/2026 | 30/09/2026 a 04/12/2026 | 18/06/2024 a 12/11/2026 |
| B | 02/06/2025 a 14/04/2026 | 30/09/2026 a 03/12/2026 | 04/01/2026 a 02/12/2026 |
| C | 03/11/2026 a 30/11/2026 | 09/11/2026 a 04/12/2026 | 03/11/2026 a 04/12/2026 |

As seis páginas de amostra, reserializadas em JSON compacto UTF-8, mediram entre 256.078 e 282.820 bytes cada. Isso mede o conteúdo JSON, não a memória residente de Python, Arrow, DuckDB ou Airflow. O contrato público oferece filtro por assinatura e não documenta filtro por esses três timestamps. `created_at` deixa de capturar alterações posteriores. `data_processamento` é um marco operacional da origem. `updated_at` é o candidato para comparar versões depois da leitura.

**Em aberto.** Alcance real das alterações retroativas, semântica dos timestamps, disponibilidade de um cursor de alteração no servidor, desempenho e pico de RAM com a pilha do projeto. Nenhum benchmark de 8 GB nem execução dlt/dbt de produção integra esta evidência.

**Teste ou decisão.** Em [[US-07 - Extração para Raw]], usar fonte dlt com gerador que solicita uma página de cada vez, libera o corpo após emitir um lote e limita paralelismo. Gravar progresso por janela apenas após persistir o lote. Manter períodos recentes sobrepostos e rodízio de janelas históricas com frequência aprovada, ou validar feed de alterações do mantenedor. Até lá, registrar a cobertura e o risco residual de correções antigas. Na Bronze, testar `MERGE` por chave confirmada, hash de conteúdo e idempotência, com metadados de lote da arquitetura. Em uma PoC no host de 8 GB, medir pico de RSS da pilha, duração e contagem, interromper após uma página e retomar, repetir lote igual e inserir uma correção sintética antiga e empate de timestamp. Aprovar o orçamento medido e a política de revarredura antes de fixar o agendamento. [[US-08 - Bronze idempotente]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]] · [dlt · recursos e produção em lotes](https://dlthub.com/docs/general-usage/resource)

## Deficiências, controles e responsáveis

**Observado na amostra.** Os riscos abaixo decorrem de medições da coleta ou de uma lacuna identificada entre a amostra e o requisito do Caso. Os testes são propostas para implementar e revisar.

| Impacto e área | Deficiência e efeito | Regra, teste ou evidência de aceite |
| --- | --- | --- |
| Alto · Engenharia / Ingestão | HTTP 200 em texto, `sumary` literal e página além do fim vazia. Risco de carga silenciosamente incompleta. | Teste de contrato da resposta com JSON, mídia, `data` lista e `sumary` coerente. Simular erro textual e página final, interromper o lote se o envelope falhar. |
| Alto · Engenharia / Ingestão | Alterações retroativas, timestamp empatado e falta de cursor de atualização documentado. | Teste de replay, retomada e correção antiga. Registrar cobertura por janela e observar hash/linhas entre lotes. Medir memória no host. |
| Médio · Engenharia / Ingestão | Exemplo 59 × payload 71, colunas só nulas e domínio futuro desconhecido. | Monitorar assinatura do esquema e tipos por lote. Alertar sobre colunas novas. Testar `try_cast` e reter causas separadas de valor ausente, inválido e sentinela. |
| Alto · Modelagem Silver/Gold | Número de contrato e SPU repetem, e órgãos têm papéis e larguras distintos. | `not_null` e `unique` na chave corrente aprovada, um registro vigente por chave, `relationships` com a dimensão deduplicada, contagem de órfãos e invariância de linhas/valor após join. |
| Alto · Modelagem Silver/Gold | Um fornecedor com dois códigos, dados de pessoa física visíveis no transporte. | Preservar zeros, conferir documento formatado × normalizado e agrupar grafias por documento. Usar chave substituta no consumo e não expor documento ou amostra nominal em evidência. |
| Alto · BI / Indicadores | Original, atualizado, pago e empenhado divergem. Despesa sem instrumento e rateio afetam o denominador. | Testes singulares de reconciliação em decimal por chave/versão e subtotal por órgão e fornecedor. Testar população aprovada por tipo e documentar a definição de cada medida. |
| Alto · BI / Indicadores | DOE ausente em 238 linhas e 18 términos atuais diferentes dos originais. | Converter ano 0001 em nulo com motivo, sinalizar inversões justificáveis e testar limites de vigência e rescisão numa data de referência fixa. |
| Médio · Modelagem / BI | `Outros` dominante, grafias diferentes e flags sem preenchimento. | Mapear rótulos canônicos em tabela versionada, manter desconhecido, adicionar `accepted_values` como alerta e reconciliar contagens antes/depois. |

**Em aberto.** Limiares aceitáveis, responsáveis pela aprovação das exceções, implementação dos testes e conciliação do painel.

**Teste ou decisão.** Engenharia valida HTTP, reprodução e retomada. Análise de Dados valida chaves, junções e calendários. BI valida medidas e população com a mentoria. Registrar o resultado de cada teste em [[US-12 - Testes de qualidade dbt]] e [[US-16 - Primeira conciliação]] quando forem executados. [[product_backlog_building|PBB]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[arquitetura_e_stack_tecnologica|Arquitetura]]

## Conclusão

**Observado na amostra.** Em 04/12/2026, a Fonte 1 entregou uma listagem paginada, um detalhe por ISN e 71 campos por registro nos recortes medidos. A evidência já permite construir casos de teste de ingestão, identidade, valores e vigência.

**Em aberto.** A US-04 continua planejada. Q-01 a Q-05 continuam abertas. O perfil da API não comprova o aceite do documento das duas fontes, a operação em 8 GB, a regra de negócio do painel ou o join com o S3.

| Pendência | Teste ou decisão que encerra a pendência |
| --- | --- |
| [[Q-01 - Escopo e acesso às fontes]] / [[US-04 - Exploração da API e do S3]] | Engenharia e Dados devem validar estrutura e acesso ao S3. Com a mentoria, acordar período, frequência e limitações e registrar endpoint, bucket e recorte em `docs/escopo_fontes.md`. |
| [[Q-02 - Grão, chaves e versão da fato]] | Provar identidade entre lotes e idempotência, validar SCD2 e aprovar população e versão por indicador. |
| [[Q-03 - Códigos e desempate do cadastro]] | Confrontar candidatos contra a chave canônica do S3, medir cobertura, duplicatas, órfãos e impacto da regra de desempate. |
| [[Q-04 - Data da evolução temporal]] | Conciliar séries por data e escolher o papel temporal e a política de ausentes. |
| [[Q-05 - Referência e janela de vencimento]] | Aprovar referência, limites, unidade e política para contrato rescindido/prorrogado após ensaio de fronteiras. |

**Teste ou decisão.** Revisão humana pendente por Engenharia de Dados, Análise de Dados e BI, com a mentoria nas definições de escopo e indicadores. Registrar data, aprovadores e critério de aceite ao concluir cada validação. [[Matriz de reconciliação]] · [[product_backlog_building|PBB]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]
