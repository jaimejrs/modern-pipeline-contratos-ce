---
id: "REGRAS"
tipo: "regra"
estado: "documentado"
resumo: "Regras que preservam códigos, contratos órfãos e totais após atualizações e reexecuções."
tags:
  - "projeto/conecta-bi"
  - "area/dados"
  - "tema/qualidade"
  - "tema/historico"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-13"
ultimo_resumo: "Separou histórico SCD2, versões técnicas e correções de cadastro."
apoio_ia: "ChatGPT"
---

# Regras de integração e histórico

## Identidade e associação

Trate o código do órgão como texto. Preserve os zeros significativos e documente a normalização em ambos os lados antes da junção. A arquitetura cita `VARCHAR` e `LPAD`. O comprimento e a regra de desempate do cadastro ainda precisam de evidência. [[Q-03 - Códigos e desempate do cadastro]] ^codigos

A proposta de [[DEC-MOD-01 - Modelo Silver e Gold]] separa unidade por (ano, codigo) de órgão por (ano, codigoorgao). As consultas usam o exercício de assinatura e preservam vínculos independentes. Recalcule os instrumentos afetados por uma correção cadastral, sem abrir uma versão contratual só pela troca de rótulo. Compare contagem de contratos distintos, linhas elegíveis e soma antes e depois da associação. Um identificador ambíguo exige registro e tratamento. [[Fonte - Cadastro de órgãos no S3]] ^cadastro-unico

Preserve cada contrato sem correspondência. No modelo previsto ele recebe `sk_orgao = -1`, com a descrição “Órgão Não Encontrado”. O valor continua compondo o total sob os filtros aplicáveis e o contrato aparece na visão de qualidade. [[IND-06 - Contratos sem órgão correspondente]] ^orfaos

## Repetição e mudança legítima

Na Bronze, a mesma entrada reprocessada pela mesma chave via `MERGE` preserva os totais do recorte. O número de lotes e de arquivos Raw pode aumentar. [[Camadas e metadados de carga]] · [[US-08 - Bronze idempotente]] ^idempotencia

A Silver mantém alterações dos instrumentos por snapshot SCD Tipo 2 em tabela Delta. Cada ISN tem no máximo uma versão aberta. O log Delta registra operações da tabela e tem retenção própria. O teste de retomada do snapshot está em [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. A consulta analítica seleciona uma versão por contrato e recorte conforme a regra aprovada. Um aumento legítimo de valor pode alterar o total. Somar valor antigo e novo para a mesma posição financeira inflaria o indicador. [[Q-02 - Grão, chaves e versão da fato]] · [[Ensaio sintético de carga]] ^historico

## Conferência

Valide tipos, datas, valores, nulos críticos e integridade entre fato e dimensões. Registre exclusões ou rejeições com o motivo. Use testes de unicidade, nulidade e relacionamentos e monitore órfãos com alerta conforme o projeto. A conciliação usa o mesmo grão e os mesmos filtros em cada camada. [[Matriz de reconciliação]] · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]] · [[arquitetura_e_stack_tecnologica|Arquitetura e stack]]
