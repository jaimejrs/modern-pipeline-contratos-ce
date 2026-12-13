---
id: "MODELO"
tipo: "modelo-dados"
estado: "documentado"
resumo: "Papéis da fato e dimensões, regra de grão e ligações com o catálogo de indicadores."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "area/bi"
  - "tema/modelagem"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Vinculou o contrato proposto da estrela à publicação Delta."
apoio_ia: "ChatGPT"
---

# Modelo dimensional e linhagem

| Objeto previsto | Origem lógica | Uso analítico |
| --- | --- | --- |
| Fato de contratos | API → Raw/Bronze → Silver com histórico → projeção Gold | Chaves e valor contratado no grão escolhido. A proposta adota `fct_contratos` do PBB e uma linha por ISN elegível no corte. |
| `dim_orgaos` | Cadastro no Amazon S3 → código tratado e deduplicado | Enriquecer o contrato com o órgão e fornecer a categoria de chave `-1`. |
| `dim_fornecedores` | Campos de fornecedor a validar na API | Permitir agrupamento coerente por identidade de fornecedor. |
| `dim_tempo` | Calendário a relacionar à data aprovada | Evolução do valor e dos contratos no mesmo recorte temporal. |

A equipe deve escrever em uma frase o que uma linha da fato representa e demonstrar que a mesma chave de contrato não soma múltiplas versões no mesmo recorte. A seleção de versão pode depender da finalidade histórica ou corrente. [[Q-02 - Grão, chaves e versão da fato]] · [[Regras de integração e histórico]]

## Persistência e consumo

A Silver entrega entidades Delta e uma view de elegibilidade. A Gold materializa as quatro tabelas acima em Delta. O painel deve usar as quatro versões identificadas na mesma publicação. O diagrama, as chaves e a transição das seeds estão em [[DEC-MOD-01 - Modelo Silver e Gold]]. As regras de publicação estão em [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. O teste amostral de [[EV-MOD-01 - Ensaio de associação e totais]] valida a cardinalidade das junções. A integração Delta ainda exige ensaio.

## Caminhos para a análise

- Órgão do contrato → código normalizado → dimensão única ou chave `-1` → concentração por órgão e monitoramento de órfãos. [[IND-02 - Concentração por órgão]] · [[IND-06 - Contratos sem órgão correspondente]]
- Fornecedor → identidade estável → contagem de contratos e soma elegível por fornecedor. [[IND-03 - Contratos e valores por fornecedor]]
- Data analítica e data de fim da vigência têm funções diferentes no painel. [[Q-04 - Data da evolução temporal]] · [[Q-05 - Referência e janela de vencimento]]

O dicionário identifica explicitamente os campos físicos ainda em investigação. [[Dicionário e mapeamento origem-destino]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]]
