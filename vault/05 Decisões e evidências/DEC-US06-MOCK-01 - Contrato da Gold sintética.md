---
id: "DEC-US06-MOCK-01"
tipo: "decisao"
estado: "proposto"
criado_em: "2026-12-11"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-11"
ultimo_resumo: "Definiu o contrato de dados fictícios para prototipagem de BI com dbt seed."
apoio_ia: "ChatGPT"
resumo: "Hipóteses explícitas de grão, dimensão e datas para a Gold sintética da US-06."
tags:
  - "projeto/conecta-bi"
  - "tema/decisao"
  - "area/engenharia"
  - "area/bi"
questao: "[[Q-02 - Grão, chaves e versão da fato]]"
substitui: ""
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[EV-API-01]]"
  - "[[EV-S3-01 - Perfil do cadastro de unidades gestoras]]"
  - "[[Catálogo das seis perguntas]]"
  - "[[DEC-FONTES-01 - Escopo operacional das fontes]]"
evidencias: []
---

# DEC-US06-MOCK-01 - Contrato da Gold sintética

## Questão e contexto

Para permitir que BI prototipe as seis perguntas da [[US-06 - Wireframe e regras temporais]] antes da Silver real, Engenharia disponibiliza quatro seeds fictícias em `transform/seeds/`, com execução documentada em [transform/README.md](../../transform/README.md). A exploração de EV-API-01 e EV-S3-01 informa quais problemas representar, não fornece valores reais ao ensaio.

## Opções e impacto

| Alternativa | Efeito | Evidência |
| --- | --- | --- |
| Usar linhas da API ou do S3 | Dependeria da fonte e exporia payload público sem necessidade | [[EV-API-01]]; [[EV-S3-01 - Perfil do cadastro de unidades gestoras]] |
| Criar amostra fictícia dimensional e testada | Permite testar relações, totais, órfãos, zeros e bordas temporais | [[Ensaio sintético de carga]]; [[Catálogo das seis perguntas]] |

## Decisão e validação

**Proposta para o protótipo:** `mock_fct_contratos` representa uma linha por `isn_sic` inventado e uma única versão corrente; `mock_dim_orgao` inclui a chave sentinela `-1`, `mock_dim_fornecedor` contém identidades fictícias e `mock_dim_tempo` contém as datas de assinatura observadas **somente no cenário inventado**. Chaves 1:N devem preservar 8 linhas e R$ 10.400,00; dois órfãos somam R$ 1.300,00. O teste de vigência usa 11/12/2026 e 30 dias inclusivos, apenas como caso de fronteira, sem fixar Q-05.

O campo `valor_contratado` representa contratação, jamais pagamento. Os códigos com zeros são textuais. A fato real, a categoria elegível de contratos, a regra de versão, o join de cadastro e a data analítica continuam abertos em Q-02, Q-03, Q-04 e Q-05. Não marcar esta simulação como evidência de ingestão ou como aprovação do modelo final.

**Validação:** artefato preparado por DE - Jaime com apoio de IA em 11/12/2026; revisão de DA - Renan e BI - Felipe e execução do CI serão registradas após ocorrerem. Documento [escopo das fontes](../../docs/escopo_fontes.md) separa o recorte de fontes da simulação.

## Notas afetadas

[[US-06 - Wireframe e regras temporais]]; [[Catálogo das seis perguntas]]; [[Q-02 - Grão, chaves e versão da fato]]; [[Q-03 - Códigos e desempate do cadastro]]; [[Q-04 - Data da evolução temporal]]; [[Q-05 - Referência e janela de vencimento]].

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-11 | DE - Jaime | ChatGPT | Criação do contrato sintético proposto |
