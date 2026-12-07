---
id: "DEC-US07-RAW-01"
tipo: "decisao"
estado: "aprovado"
criado_em: "2026-12-07"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-07"
ultimo_resumo: "Registrou aprovação de Jaime para o desenho Raw da US-07, mantendo pendências de escopo e testes."
apoio_ia: "ChatGPT"
resumo: "Proposta verificável da US-07 para extração fiel das duas fontes em Raw no MinIO."
tags:
  - "projeto/conecta-bi"
  - "tema/decisao"
  - "area/engenharia"
  - "tema/ingestao"
questao: "[[Q-01 - Escopo e acesso às fontes]]"
substitui: ""
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[US-07 - Extração para Raw]]"
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Camadas e metadados de carga]]"
  - "[[arquitetura_e_stack_tecnologica]]"
evidencias: []
---

# Proposta de ingestão da US-07 para Raw

## Questão e contexto

A US-07 (PBB, Sprint 2) pede extração `dlt` da API e do S3 para Raw em Parquet comprimido, fiel à origem e com erros/retries; o aceite requer carga completa do **período acordado** no MinIO com metadados. A arquitetura define Raw imutável por data de extração. O período, a frequência, a substituição do CSV e a localização física final ainda dependem da US-04, Q-01 e Q-06. Esta nota é um desenho proposto, não evidência de carga nem aprovação desses parâmetros.

## Opções e impacto

| Alternativa | Efeito sobre dados e operação | Evidência para comparar |
| --- | --- | --- |
| Ler toda a API sem recorte e usar o último `updated_at` como cursor | A API observada só documenta filtro por assinatura; correções antigas poderiam escapar. | EV-API-01, seção Incremental. |
| Ler janelas fechadas de assinatura com revarredura planejada e registrar cobertura | Permite limitar memória e repetir janelas; exige política explícita de revisita para correções retroativas. | Comparar lotes da mesma janela em dias diferentes. |
| Juntar ou deduplicar as fontes na Raw | Perde a cópia fiel e esconde divergências de códigos. | EV-S3-01: 54 de 200 pares não coincidiram. |

**Decisão aprovada:** segunda alternativa, sem junção nem deduplicação na Raw. Jaime (Engenharia de Dados) aprovou esta sugestão nesta conversa em 07/12/2026. A Bronze e a Silver tratam identidade, versões e associação, conforme US-08 e US-10. A aprovação do desenho não comprova carga executada, aceite da US-07 nem resolve os parâmetros pendentes.

## Contrato proposto de extração

1. **API:** receber intervalo fechado de `data_assinatura_inicio` e `data_assinatura_fim` em `DD/MM/AAAA`, informar `page` a partir de 1, requisitar uma página por vez e emitir as linhas sem renomear campos físicos. Validar `Content-Type` JSON, objeto com `data` lista e `sumary` coerente antes de aceitar a página. HTTP 200 `text/plain` é falha. Página vazia além do fim é término esperado apenas depois de conferir o envelope; mudança inesperada de total ou página falha a janela e exige revarredura. Impor limite configurável de páginas e tempo para o ensaio. A ordenação entre chamadas não é garantida. [[EV-API-01#Contrato HTTP e paginação]]
2. **S3 externo:** ler o objeto explicitamente informado em configuração; não supor que o bucket permita listagem ou que outro arquivo seja público. Validar HEAD/GET quando disponível, cabeçalho e quantidade de colunas, preservar todos os campos como texto na extração (inclusive `codigo`, `codigoorgao` e `cnpj`), calcular SHA-256 enquanto lê e registrar tamanho/ETag/Last-Modified como atributos observados, sem tratar ETag como hash. Não registrar linhas nominais em logs. Uma nova versão do objeto gera outro lote. [[EV-S3-01 - Perfil do cadastro de unidades gestoras]]
3. **Raw no MinIO:** um lote identificável por fonte, janela ou objeto, instante UTC e identificador de execução, em Parquet comprimido. Particionar pela **data da extração** `year=/month=/day=`; cada arquivo é escrito uma única vez em caminho de lote distinto. Preservar valores de origem, nulos e grafias; metadados de extração ficam em manifesto separado ou colunas técnicas claramente identificadas. O caminho concreto por ambiente será decidido em Q-06. A Raw pode conter a mesma entidade em lotes diferentes. [[Camadas e metadados de carga]]
4. **Conclusão e retomada:** registrar no manifesto janela/objeto, URLs públicas sem parâmetros sensíveis, páginas lidas, contagem, hashes e caminhos dos arquivos, versão de código, início/fim e resultado. Marcar lote completo e avançar checkpoint **somente depois** de validar todas as páginas, gravar arquivos e verificar o manifesto. Se falhar, preservar o lote parcial como incompleto e repetir a janela em novo lote; consumidores ignoram lotes incompletos. Para o S3, detectar mudança do objeto durante a leitura pela comparação dos metadados/hash e repetir se necessário. Não usar apenas número da última página como cursor permanente.
5. **Falhas transitórias:** timeout, 429 e 5xx recebem tentativas limitadas com backoff e `Retry-After` quando houver; 4xx definitivo, 200 textual, JSON inválido e esquema inesperado encerram o lote com erro saneado. Não logar payload, CPF/CNPJ nem credenciais. Limitar concorrência inicialmente a uma página por vez no servidor de 8 GB. [[EV-API-01#Deficiências, controles e responsáveis]]

## Validação e aceite a executar

| Ensaio | Resultado esperado |
| --- | --- |
| Uma janela curta multipágina e o CSV observado, em desenvolvimento | Contagem de linhas Raw = soma das páginas válidas / linhas CSV; campos e zeros à esquerda preservados; hash do CSV conferido com EV-S3-01 se o objeto ainda for o mesmo. |
| Respostas simuladas: 200 textual, página vazia, JSON inválido, 429 e 5xx | Erro de contrato interrompe lote; término legítimo não cria linha; retry limitado respeita `Retry-After`; checkpoint não avança na falha. |
| Interromper após uma página e reiniciar | Nenhum lote incompleto é publicado para Bronze; reexecução gera lote completo auditável. |
| Repetir janela e introduzir correção antiga sintética | Raw guarda as duas capturas; Bronze posterior compara hashes e não duplica totais (US-08). |
| Medir no host | Registrar pico de RSS, tempo, contagens, quantidade de arquivos e espaço; ajustar tamanho das janelas ao limite real de 8 GB. |

A evidência de aceite deve trazer somente agregados, hashes, janela/objeto, lote, caminho lógico no MinIO e resultado dos ensaios, usando [[Modelo - Evidência de validação]]. A carga **completa do período acordado** só pode ser afirmada depois que US-04/Q-01 fixarem o recorte, a execução cobrir todas as janelas e as contagens forem reconciliadas. A amostra de 200 contratos e o CSV de EV-S3-01 não satisfazem por si o aceite da US-07.

## Pendências para revisão

- Jaime e mentoria: período inicial, cadência, tratamento de substituição do CSV, limites de consumo da API e revarredura de períodos históricos (US-04/Q-01).
- Jaime: matriz de buckets/prefixos e permissões de desenvolvimento e produção (Q-06).
- Renan: grão e chave de comparação Bronze, sem usar o join para filtrar contratos (Q-02/Q-03, US-08/US-10).

## Notas afetadas

[[US-07 - Extração para Raw]] · [[US-04 - Exploração da API e do S3]] · [[Q-01 - Escopo e acesso às fontes]] · [[Q-06 - Buckets e prefixos por ambiente]] · [[Camadas e metadados de carga]]

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-07 | DE - Jaime | ChatGPT | Criou proposta de contrato Raw e ensaios da US-07. |
| 2026-12-07 | DE - Jaime | ChatGPT | Aprovou a sugestão no chat; parâmetros e execução permanecem pendentes. |
