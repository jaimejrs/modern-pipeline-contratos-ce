---
id: "S3"
tipo: "fonte-dados"
estado: "documentado"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Vinculou o confronto entre exercícios e os nove códigos ausentes."
apoio_ia: "ChatGPT"
resumo: "Origem externa dos códigos e descrições de órgãos usados para enriquecer contratos."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "area/dados"
  - "tema/fontes"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
---

# Fonte - Cadastro de órgãos no S3

O bucket no **Amazon S3** fornece um CSV de unidades gestoras e códigos de órgãos. O objeto observado em 06/12/2026 foi `s3://mentoria-datasets/unidade_gestora_202612050722.csv`, acessível por GET público sem credenciais. Isto não comprova listagem do bucket, acesso a outros objetos ou política de atualização. O período de análise e a frequência de substituição ainda precisam de acordo com a mentoria. Credenciais, se vierem a ser necessárias, ficam fora do repositório. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]] · [[Q-01 - Escopo e acesso às fontes]]

| Verificação no cadastro | Por que importa |
| --- | --- |
| Tipo e largura observada do código | Uma conversão para inteiro pode perder zeros significativos. |
| Um código com mais de uma descrição | A junção pode multiplicar contratos. Registre duplicatas e proponha critério reprodutível de desempate. |
| Código da API ausente no cadastro | O contrato e seu valor precisam continuar no DW. Registre a ocorrência na qualidade. |
| Versão, data ou prioridade da linha | Só use como desempate se o campo existir e se Dados validar a regra. |

A Silver prepara uma correspondência por código elegível antes da junção. O exemplo de teste está em [[Ensaio sintético de carga]]. Os parâmetros de normalização ficam em [[Q-03 - Códigos e desempate do cadastro]]. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[US-10 - Silver e cadastro de órgãos]]

## Perfil observado em 06/12/2026

[[EV-S3-01 - Perfil do cadastro de unidades gestoras]] registra o hash do objeto, o cabeçalho de 16 colunas, a distribuição das 5.023 linhas por ano (2022–2026) e o teste de associação com 200 contratos da API. `codigo` tem seis caracteres, é único em `(ano,codigo)` na amostra completa do CSV e preserva zeros iniciais. `codigoorgao` tem oito caracteres e se repete: a chave `(ano,codigoorgao)` acumula 4.353 linhas além da primeira por grupo. As contagens não demonstram erro cadastral por si só; há várias unidades gestoras por órgão.

Na amostra da API, a gestora foi encontrada em 200/200 contratos no recorte 2026, mas o par gestora–órgão só em 146/200. A verificação entre exercícios foi repetida na nova consulta de 13/12, descrita abaixo. Não interpretar `ano` automaticamente como vigência, nem trocar o órgão da API pelo do cadastro antes de decisão de Dados. [[Q-01 - Escopo e acesso às fontes]] · [[Q-03 - Códigos e desempate do cadastro]]

## Nova consulta de 13/12/2026

[[EV-MOD-01 - Ensaio de associação e totais]] encontrou 54 contratos sem órgão em novembro, distribuídos por nove códigos ausentes nos cinco exercícios do CSV. A população pode ter mudado desde a primeira extração. Separar a correspondência de unidade da de órgão conforme [[DEC-MOD-01 - Modelo Silver e Gold]]. A interpretação institucional desses códigos continua pendente.
