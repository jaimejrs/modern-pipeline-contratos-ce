---
id: "REG"
atualizado_por: "DA - Renan"
atualizado_em: "2026-12-31"
ultimo_resumo: "Vinculou a validação da Silver em cópia do DuckDB (EV-SILVER-02)."
apoio_ia: "ChatGPT"
tipo: "registro"
estado: "documentado"
resumo: "Questões abertas, decisões técnicas e registro dos resultados observados."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/decisao"
  - "tema/evidencia"
fontes:
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
  - "[[arquitetura_e_stack_tecnologica]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# Registro de decisões e evidências

## Modelagem e publicação

- [[EV-SILVER-02 - Validação da Silver em cópia do DuckDB]] registra o build da Silver após o ajuste da data de assinatura.

- [[EV-SILVER-01 - Persistência do histórico de contratos em Delta]] registra a carga inicial, a correção e a reaplicação do snapshot com dados sintéticos.

- [[EV-MOD-02 - Associacao anual da Silver piloto]] registra as chaves, a cobertura por gestora e órgão e a conciliação dos 2.750 instrumentos do lote piloto pelo ano de assinatura.

- [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]] registra a escolha de Parquet na Raw e Delta nas demais camadas, além dos ensaios pendentes no MinIO e no Power BI.
- [[DEC-MOD-01 - Modelo Silver e Gold]] detalha as entidades Silver, o SCD2 e a estrela proposta para a US-05. Q-02 a Q-05 aguardam validação das regras de negócio.
- [[EV-MOD-01 - Ensaio de associação e totais]] compara as junções na amostra de 600 registros da API e 5.023 linhas do cadastro. O ensaio correto preservou 362 instrumentos elegíveis e R$ 140.251.922,33.

## Fontes e escopo operacional

[[DEC-FONTES-01 - Escopo operacional das fontes]] registra o recorte proposto para a API e o CSV. O detalhamento de endpoint, filtros, paginação, erros, limites, objeto, esquema, SHA, período e revarredura está em [docs/escopo_fontes.md](../../docs/escopo_fontes.md). A política depende de revisão interna e Q-01 permanece aberta; a carga integral ainda não foi executada.

## Operação do servidor

[[EV-OPS-02 - Sincronização da main no Ubuntu]] documenta a cópia isolada do código, a restauração e a validação pendente no servidor.

[[EV-OPS-01 - Monitoramento do servidor por usuário]] registra o painel por SSH, a comparação de execuções e o ensaio do Metabase com dados sintéticos. A coleta em campo aguarda instalação.

[[DEC-OPS-01 - Revogação manutenção e backup do servidor]] reúne os procedimentos propostos da Sprint 1, resultados relatados dos testes manuais de recuperação em 2026-12-10 e pendências de aprovação, autorização OAuth e automação. Não comprova agendamento ativo.

## Monorepo e integração contínua

[[EV-CI-01 - Conferência de monorepo e proteção da main]] registra a inspeção da SCRUM-102, a lista vazia de checks obrigatórios e a preparação dos ensaios SCRUM-103 e SCRUM-104. A configuração efetiva de bloqueio ainda precisa ser concluída e testada.

## Aceite da equipe na Sprint 1

[[EV-ACEITE-01 - Aceite e revisão da equipe na Sprint 1]] reúne evidências técnicas e o aceite verbal informado por DE - Jaime para Renan e Felipe, com datas das reuniões informadas por Jaime.

## Questões a levar ao time

| Questão | Onde repercute |
| --- | --- |
| [[Q-01 - Escopo e acesso às fontes]] | Fontes, período e frequência de atualização. |
| [[Q-02 - Grão, chaves e versão da fato]] | Chave, grão, histórico e nome físico da fato. |
| [[Q-03 - Códigos e desempate do cadastro]] | Associação entre código do contrato e cadastro no S3. |
| [[Q-04 - Data da evolução temporal]] | Evolução temporal e seleção do período. |
| [[Q-05 - Referência e janela de vencimento]] | Lista de vigências e casos de fronteira. |
| [[Q-06 - Buckets e prefixos por ambiente]] | Endereçamento físico das camadas por ambiente. |
| [[Q-07 - Consumo da Gold e formatos do Power BI]] | Atualização do BI e consistência entre PBIP e PBIX. |

## Registrar uma decisão

Crie uma nota nesta pasta com [[Modelo - Decisão técnica]]. Vincule a questão, as opções, a decisão, quem validou, a data e o registro de aprovação. Depois, mude o estado da questão para `resolvido` e atualize a ficha que a consome. Se a decisão mudar, preserve o histórico e faça a nova apontar para a anterior.

## Registrar um resultado

Use [[Modelo - Evidência de validação]] para resultados de carga, teste ou conciliação. Informe versão, recorte, consulta, esperado, observado e diferença. Anexe somente material saneado ou uma referência sem credencial. Vincule a evidência na história antes de alterar o andamento. Para a review e o handoff, use [[Modelo - Review e retrospectiva]] e [[Modelo - Sessão e passagem de contexto]].

Consulte as visões **Questões abertas** e **Evidências** em [[Painel do projeto.base|Painel do projeto]]. A exploração da Fonte 1 está registrada em [[EV-API-01|Profiling da API de contratos]]. A validação conjunta com o S3 segue em [[Q-01 - Escopo e acesso às fontes]]. Os seis documentos contêm o plano e os critérios para medir o resultado. [[Entrega final e avaliação]]
