---
id: "S3"
tipo: "fonte-dados"
estado: "documentado"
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

O bucket no **Amazon S3** contém arquivos de códigos e descrições de órgãos. O acesso é previsto para os integrantes. Bucket, caminho, formato e período de referência devem ser registrados depois da exploração. Credenciais ficam no mecanismo de segredos da equipe. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]] · [[Q-01 - Escopo e acesso às fontes]]

| Verificação no cadastro | Por que importa |
| --- | --- |
| Tipo e largura observada do código | Uma conversão para inteiro pode perder zeros significativos. |
| Um código com mais de uma descrição | A junção pode multiplicar contratos. Registre duplicatas e proponha critério reprodutível de desempate. |
| Código da API ausente no cadastro | O contrato e seu valor precisam continuar no DW. Registre a ocorrência na qualidade. |
| Versão, data ou prioridade da linha | Só use como desempate se o campo existir e se Dados validar a regra. |

A Silver prepara uma correspondência por código elegível antes da junção. O exemplo de teste está em [[Ensaio sintético de carga]]. Os parâmetros de normalização ficam em [[Q-03 - Códigos e desempate do cadastro]]. [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[US-10 - Silver e cadastro de órgãos]]
