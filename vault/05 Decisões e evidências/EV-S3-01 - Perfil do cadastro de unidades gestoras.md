---
id: "EV-S3-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-06"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Registrou perfil agregado do CSV de unidades gestoras e cobertura de 200 contratos da API."
apoio_ia: "ChatGPT"
resumo: "Perfil do cadastro de unidades gestoras no S3 e comparação amostral das chaves com contratos de novembro de 2026."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "tema/fontes"
  - "tema/orgaos"
  - "area/engenharia"
  - "area/dados"
historias:
  - "[[US-04 - Exploração da API e do S3]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[Fonte - Cadastro de órgãos no S3]]"
  - "[[EV-API-01]]"
  - "[[product_backlog_building]]"
questoes:
  - "[[Q-01 - Escopo e acesso às fontes]]"
  - "[[Q-03 - Códigos e desempate do cadastro]]"
---

# EV-S3-01 - Perfil do cadastro de unidades gestoras

## Execução

Em 06/12/2026, Jaime executou no servidor Ubuntu uma consulta HTTP HEAD, baixou o objeto para `/tmp` (fora do Git) e informou os resultados de um perfil com `csv.DictReader` da biblioteca padrão do Python. O objeto público consultado foi [`s3://mentoria-datasets/unidade_gestora_202612050722.csv`](https://mentoria-datasets.s3.amazonaws.com/unidade_gestora_202612050722.csv). O acesso anônimo a **esse objeto** respondeu HTTP 200; isto não comprova permissão para listar o bucket nem garante acesso a futuros arquivos.

Metadados observados no HEAD: `Content-Type: text/csv`, `Content-Length: 1027297` bytes, `Last-Modified: 2026-12-05 10:23:25 GMT`, `Accept-Ranges: bytes` e criptografia S3 `AES256`. SHA-256 calculado por Jaime após o download: `f93422a36ece9462672529695801796fbd89790b3383eba40a1171c4f21fd231`. O ETag observado foi `"8da246969f3e8d05bbfbc71cfb08e8ea"`; não foi assumido como checksum MD5 do conteúdo. Esses metadados identificam o arquivo observado, não uma política de atualização.

## Recorte e método

O CSV foi lido como UTF-8 com cabeçalho e vírgula delimitadora; contém 16 colunas: `id`, `codigo`, `titulo`, `cnpj`, `codigoorgao`, `sigla`, `tipoadministracao`, `tipoug`, `gestao`, `created_at`, `updated_at`, `ano`, `codigopoder`, `nomepoder`, `codigouf`, `nomemunicipio`. Nenhum valor de CNPJ ou linha nominal foi preservado nesta evidência.

O perfil percorreu as 5.023 linhas e contou anos, ausentes, largura, zeros iniciais e repetições das chaves `(ano, campo)`. Para o confronto, Jaime consultou somente as páginas 1 e 2 do filtro de assinatura `01/11/2026` a `30/11/2026` da API de contratos, totalizando 200 linhas. Os pares foram comparados por igualdade textual, sem remover zeros, contra as linhas `ano = 2026` do CSV: `(cod_gestora, cod_orgao)` da API versus `(codigo, codigoorgao)` do S3. Não houve carga no MinIO, join materializado nem teste de soma de valores nesta sessão.

| Métrica ou cenário | Observado | Interpretação |
| --- | ---: | --- |
| Linhas do CSV | 5.023 | Arquivo pequeno para perfil sequencial. |
| Linhas por ano | 2022: 967; 2023: 992; 2024: 1.008; 2025: 1.022; 2026: 1.034 | `ano` precisa ser considerado na seleção da versão do cadastro. Sua semântica exata não foi validada. |
| `id` | 0 ausentes; largura 4: 4.251 e 5: 772; 0 repetições por `(ano,id)` | Unicidade global entre anos não foi testada. |
| `codigo` | 0 ausentes; 6 caracteres em 5.023 linhas; 101 começam por zero; 0 repetições por `(ano,codigo)` | Chave candidata de unidade gestora dentro de um ano, sujeita à validação de domínio e histórico. |
| `codigoorgao` | 0 ausentes; 8 caracteres em 5.023 linhas; 96 começam por zero; 4.353 linhas excedentes por `(ano,codigoorgao)` | Um código de órgão se repete em várias linhas; juntar diretamente por este campo pode multiplicar contratos. |
| API: `cod_gestora` presente em `codigo` de 2026 | 200/200 (100%) | Cobertura nesta amostra, não prova equivalência semântica em toda a base. |
| API: `cod_orgao` presente em `codigoorgao` de 2026 | 146/200 (73%) | 54 contratos não encontraram esse código de órgão no recorte 2026. |
| Par `(cod_gestora, cod_orgao)` presente no CSV de 2026 | 146/200 (73%) | 54 contratos têm gestora encontrada, mas o par completo não coincide. |

## Conclusão

**Observado.** Os comprimentos e a cobertura fazem de `codigo` ↔ `cod_gestora` e `codigoorgao` ↔ `cod_orgao` candidatos à associação. Na amostra, a gestora cobre 200 contratos, enquanto o órgão e o par cobrem 146. A divergência de 54 contratos **não deve ser interpretada como 54 órgãos distintos**, nem usada para descartar contratos ou alterar valores. O cadastro contém linhas de anos distintos; não se deve juntar todas elas a cada contrato sem recorte e regra de versão. Preservar os códigos como texto, inclusive zeros à esquerda. [[EV-API-01#Códigos de órgão e associação ao S3]] · [[Q-03 - Códigos e desempate do cadastro]]

**Em aberto.** Renan (Análise de Dados) e Jaime precisam identificar a causa dos 54 desencontros: concentração por gestora, eventual correspondência em outro ano, relação com `cod_secretaria`, vigência do cadastro e política para códigos divergentes. A amostra são as primeiras duas páginas de um único mês; a API e o arquivo podem mudar. A mentoria ainda deve confirmar período, frequência, substituição de arquivos e escopo do objeto público. A US-04 continua sem aceite formal e `docs/escopo_fontes.md` permanece pendente. [[Q-01 - Escopo e acesso às fontes]] · [[US-04 - Exploração da API e do S3]]

**Próximo teste.** Comparar os 54 casos com as versões 2022–2025 por `codigo` e `codigoorgao`, medir quantos códigos distintos estão envolvidos e verificar candidatos alternativos de órgão, sempre com agregados e sem expor CNPJ. Antes do join da Silver, aprovar o grão e a regra temporal com Dados, deduplicar a dimensão no grão aprovado e testar invariância de contagem e soma. Preservar contratos sem associação conforme a regra de órfãos do Caso da mentoria, p. 3, e da [[Regras de integração e histórico]]. A evidência foi reportada por Jaime; revisão humana da interpretação e decisão de modelagem ainda pendentes.
