---
id: "API"
tipo: "fonte-dados"
estado: "documentado"
resumo: "API pública de contratos do Ceará Transparente. Três janelas de assinatura, 600 registros e 71 campos verificados em 04/12/2026."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "area/dados"
  - "tema/fontes"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
evidencias:
  - "[[EV-API-01]]"
---

# Fonte - Contratos do Ceará Transparente

A Fonte 1 fornece os instrumentos a vincular ao cadastro de órgãos do S3 para analisar contratação por órgão, fornecedor e tempo. A evidência de 04/12/2026 reúne a coleta reproduzível, a distribuição de cada campo e os testes pendentes. [[EV-API-01|Abrir o profiling completo]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]]

## Observado na amostra

| Tema | Contrato de leitura verificado em 600 registros, páginas 1 e 2 de três meses |
| --- | --- |
| Acesso | GET público na listagem `/transparencia/contratos/contratos`, com `data` e `sumary`. O detalhe `/{isn_sic}` recebe inteiro no caminho e devolve um objeto. [Swagger v1](https://api-dados-abertos.cearatransparente.ce.gov.br/api-docs/v1/swagger.yaml) |
| Filtros e paginação | `page` e o par `data_assinatura_inicio` / `data_assinatura_fim` em `DD/MM/AAAA`. Sem datas, retornou a primeira página do histórico. Datas em ISO ou em apenas uma ponta retornaram 200 `text/plain`. Página maior que `total_pages` devolveu 200, lista vazia e tamanho zero. [[EV-API-01#Contrato HTTP e paginação]] |
| Tamanho e ordem | 100 registros por página cheia. Valores 1 e 101 para `records_per_page` resultaram nos mesmos 100 registros. Os pares de páginas não tinham `id` em comum. A repetição imediata de A1 manteve a ordem. Latência HTTP mediana de 632 ms e P95 de 1.232 ms em 15 chamadas. [[EV-API-01#Ordem e repetibilidade]] |
| Esquema | 71 campos em cada linha, 59 no exemplo desta versão do Swagger e 12 adicionais no payload. A grafia física inclui `descriaco_edital`. `null`, texto vazio, `Sem Íntegra` e ano 0001 requerem tratamentos distintos. [[EV-API-01#Inventário de campos e tipos]] |
| Identidade | `id` e `isn_sic` foram únicos em 600/600. Só 250 tinham `num_contrato` utilizável, com 175 números distintos. `cod_orgao` e `cod_secretaria` têm 8 caracteres, `cod_gestora` e `cod_concedente` têm 6. Zeros iniciais têm de ser preservados. [[EV-API-01#Identidade do contrato e grão]] · [[EV-API-01#Códigos de órgão e associação ao S3]] |
| Fornecedor | O documento sem pontuação tinha 11 ou 14 dígitos e equivaleu ao documento formatado após normalização em 600/600. Um documento correspondeu a dois códigos internos. Usar só agregados ou dados sintéticos na documentação. [[EV-API-01#Fornecedor e identificação do credor]] |
| Valores, datas e incremental | `valor_contrato` coincidiu com o original em 600 linhas. O atualizado foi maior em 14. O DOE faltou ou era sentinela em 238. Os 400 registros de 2024/2025 tiveram `updated_at` em 2026. [[EV-API-01#Valores financeiros e conciliação]] · [[EV-API-01#Linha do tempo e vigência]] · [[EV-API-01#Incremental e operação com 8 GB]] |

## Em aberto

O escopo conjunto da API e do S3, o período e a frequência exigem validação com a mentoria. A especificação consultada não documenta cursor de atualização, desempate da ordenação, teto contratual ou política de rate limit. O tamanho de página observado é evidência operacional. Permanecem pendentes a chave histórica, o join com o S3, a definição de valor contratado, a data analítica e a janela de vigência. [[Q-01 - Escopo e acesso às fontes]] · [[Q-02 - Grão, chaves e versão da fato]] · [[Q-03 - Códigos e desempate do cadastro]] · [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]]

## Teste ou decisão para fechar

Engenharia e Dados devem comparar as chaves do S3, reprocessar janelas de assinatura e medir pico de memória, retomada e idempotência do dlt no host de 8 GB. BI deve reconciliar valores e datas com uma versão elegível por instrumento. Registrar endpoint, bucket, período, frequência e limitações em `docs/escopo_fontes.md` após a validação conjunta. O Caso exige que pagamentos tenham fonte própria. [[US-04 - Exploração da API e do S3]] · [[Fonte - Cadastro de órgãos no S3]] · [[Dicionário e mapeamento origem-destino]] · [[Camadas e metadados de carga]] · [[EV-API-01#Deficiências, controles e responsáveis]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]
