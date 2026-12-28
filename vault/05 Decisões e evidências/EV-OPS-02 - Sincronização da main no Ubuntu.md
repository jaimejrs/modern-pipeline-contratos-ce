---
id: "EV-OPS-02"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-28"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-28"
ultimo_resumo: "Documentou a sincronização isolada da main e a verificação pendente no Ubuntu."
apoio_ia: "ChatGPT"
resumo: "Ensaio do timer, da troca de versão, da restauração e do histórico no painel."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
historias:
  - "[[US-13 - Entrega contínua em produção]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "[[product_backlog_building]]"
  - "[[EV-OPS-01 - Monitoramento do servidor por usuário]]"
---

# EV-OPS-02 - Sincronização da main no Ubuntu

## Execução

Em 28/12/2026, Engenharia preparou a cópia isolada, o agendamento, o histórico e a quinta aba do monitor a partir da main `2480efa`. Consulte o [guia operacional](../../sincronizacao/README.md) e os [testes](../../tests/test_sincronizacao.py).

O PBB, Sprint 3, US-13 e a seção 5 do guia de infraestrutura preveem um runner no Ubuntu. Para a sincronização inicial, a escolha foi consultar a main a partir do servidor. O projeto é público e o [GitHub alerta para o risco de runners próprios em repositórios públicos](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners). O timer não executa workflows do repositório.

## Recorte e método

O ensaio local usou uma origem Git temporária e um diretório isolado. Cada tentativa concluída grava um evento SQLite. O painel consulta o mesmo histórico de leitura para todos os perfis autorizados.

| Cenário | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| Primeira atualização, repetição e avanço | Cópia limpa e duas versões após três atualizações | Conforme | A repetição preservou o SHA. |
| Origem indisponível ou nova árvore incompleta | Manter a última cópia válida | Conforme | A tentativa registrou falha. |
| Alteração ignorada pelo Git, divergência ou destino ocupado | Bloquear a troca | Conforme | Conteúdo preservado. |
| Restauração seguida de consulta e retomada | Preservar a versão até retomada | Conforme | Duas mudanças pendentes no ensaio. |
| Execuções sobrepostas | Recusar a segunda | Conforme | O bloqueio protegeu o diretório. |

A verificação das unidades foi estática. A aba foi exercitada em navegador com dados de teste nas larguras de 390, 890 e 1.366 pixels. A primeira instalação no servidor e a comunicação real com o GitHub precisam de confirmação no Ubuntu.

## Conclusão

Após instalar, conferir o SHA e o segundo ciclo no painel. Comparar a próxima atualização com um merge na main e registrar a duração e o custo do serviço. A entrega automatizada, o alvo dbt de produção e a publicação validada da Gold continuam pendentes conforme [[US-13 - Entrega contínua em produção]] e [[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]. Revisão humana pendente.
