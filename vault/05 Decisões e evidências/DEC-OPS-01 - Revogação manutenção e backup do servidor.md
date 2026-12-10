---
id: "DEC-OPS-01"
tipo: "decisao"
estado: "proposto"
criado_em: "2026-12-10"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-10"
ultimo_resumo: "Consolidou procedimento e teste integrado com backup da automação, seis arquivos conferidos e retenção aplicada."
apoio_ia: "ChatGPT"
resumo: "Procedimento proposto de revogação, manutenção, backup e recuperação do servidor Conecta-BI."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/decisao"
questao: "Operação e continuidade do servidor na Sprint 1"
substitui: ""
responsaveis:
  - "DE - Jaime"
fontes:
  - "[[US-01 - Servidor e acesso da equipe]]"
  - "[[US-02 - MinIO e Airflow]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
  - "https://rclone.org/drive/"
  - "https://rclone.org/crypt/"
evidencias: []
---

# DEC-OPS-01 - Revogação, manutenção e backup do servidor

## Questão e contexto

A task da Sprint 1 solicita documentar revogação de acesso e rotina de atualização/backup. Relaciona-se à infraestrutura e acesso da US-01 e aos serviços da US-02. A fonte Infraestrutura, Colaboração Remota e DataOps, §§2–3, descreve provisionamento e acesso; frequências e retenções foram aprovadas por DE - Jaime em 2026-12-10. O procedimento completo permanece proposto para revisão humana.

Jaime autorizou a assinatura como DE - Jaime. As evidências abaixo são saídas de comandos fornecidas por ele nesta conversa em 2026-12-09/10, não execução direta pelo assistente. O agendamento foi ativado e o serviço completo foi executado manualmente. Não houve revogação real nem manutenção/reboot executado nesta sessão.

## Ambiente observado

- Ubuntu 26.04.1 LTS; aproximadamente 7 GiB de RAM, swap de 4 GiB e disco de 233 GB.
- Contas individuais jaime, renan e felipe; somente Jaime apareceu no grupo sudo. Acesso Docker exige sudo.
- Compose no diretório do projeto dentro da home de Jaime: PostgreSQL 16, Airflow 3.4.0 e MinIO local conecta-bi/minio:2025-10-15.
- Volumes postgres-data e minio-data; buckets lake-dev e lake-prod.
- unattended-upgrades ativo; atualização diária habilitada. Origens efetivas e política completa de reboot ainda não auditadas. Foi observado kernel pendente de reinicialização.

## Opções e impacto

| Alternativa | Efeito | Evidência / decisão |
| --- | --- | --- |
| Cópia apenas no disco do servidor | Não protege contra perda do equipamento | Não usar como única cópia |
| Google Drive com rclone crypt | Cópia externa criptografada; exige proteção das chaves e autorização estável | Envio e download comparados sem diferenças |
| Copiar volume PostgreSQL ativo | Não assegura consistência por simples cópia de arquivos | Usar exportação lógica e teste de restauração |
| Arquivar MinIO parado | Preserva arquivos e metadados do volume; provoca indisponibilidade breve | Extração e inicialização isolada testadas |

## Procedimento de revogação de acesso

Responsável operacional proposto: DE - Jaime. Executar após solicitação identificada ou incidente, registrando responsável, motivo, data e escopo, sem segredos.

1. Confirmar a identidade e as contas a revogar. Preservar uma sessão administrativa e acesso de recuperação; nunca aplicar ao próprio administrador por engano.
2. Retirar compartilhamento, associação e permissões do integrante no Tailscale, verificando todos os caminhos que concedem acesso ao servidor. Não remover o servidor inteiro da rede para revogar apenas uma pessoa.
3. Bloquear novos acessos Linux por configuração efetiva do SSH/PAM e expiração da conta; remover as chaves autorizadas e desabilitar outros mecanismos de login. Bloquear somente a senha não impede autenticação por chave. Validar configuração SSH antes de recarregar o serviço.
4. Encerrar sessões SSH/VS Code e processos do usuário após identificar impactos. Conferir tarefas agendadas, serviços de usuário, túneis e acessos delegados. Preservar arquivos para transferência; não excluir a home automaticamente.
5. Revogar identidades, sessões e chaves individuais do MinIO e Airflow conforme o mecanismo de autenticação efetivamente instalado. Retirar acessos GitHub, Jira e Google Cloud/Drive quando fizerem parte do desligamento do projeto.
6. Rotacionar segredos compartilhados que a pessoa conhecia, inclusive credenciais administrativas ou de serviço. Atualizar consumidores e validar pipelines após a rotação. Remover acesso à cópia das chaves de backup quando aplicável.
7. Testar negação de uma nova conexão e encerramento das sessões antigas; confirmar que o administrador continua entrando e serviços autorizados permanecem disponíveis. Registrar somente resultados saneados.

Validação pendente: simulação com conta descartável e revisão humana do procedimento. A revogação no Tailscale não substitui a revogação das contas nos serviços.

## Rotina de atualização proposta

1. Revisar semanalmente atualizações disponíveis e alertas; tratar vulnerabilidades críticas com prioridade. Janela ordinária aprovada por Jaime: domingo às 09h, America/Fortaleza; comunicar a equipe antes de cada manutenção.
2. Comunicar janela, confirmar ausência de ingestões manuais/tarefas ativas e obter um backup externo conferido antes de mudanças com risco de indisponibilidade.
3. Registrar versões e estado dos contêineres, espaço disponível, configuração e ponto de recuperação. Revisar a lista de pacotes antes de aplicar atualizações.
4. Atualizar pacotes do Ubuntu na janela. Avaliar reinicialização pelo estado do sistema e confirmar acesso de recuperação antes de reiniciar. Não executar upgrade de distribuição como manutenção rotineira.
5. Atualizar imagens e dependências do projeto separadamente, por versão explícita, com revisão e validação. Não executar pull indiscriminado de imagens. Para o MinIO comunitário local, preservar imagem atual e avaliar origem, compatibilidade e plano de retorno.
6. Após manutenção, verificar SSH/Tailscale, contêineres, saúde do PostgreSQL/MinIO, UIs do Airflow/MinIO e execução de tarefa sintética. Confirmar kernel após reboot, quando aplicável.
7. Em falha, interromper novas cargas e usar configuração/imagem anterior. Migração de banco pode exigir restauração, não apenas troca da imagem. Registrar impacto, testes e recuperação.

## Rotina de backup implantada

Destino externo configurado: Google Drive pessoal por gdrive, com envio exclusivamente via backup_crypt. Não registrar credenciais ou conteúdo dos arquivos de configuração no vault.

| Item | Método | Frequência implantada |
| --- | --- | --- |
| PostgreSQL / Airflow | pg_dumpall com falha imediata quando senha ausente, timeout, log privado e conferência do arquivo | Diário e antes de manutenção |
| MinIO | Interromper escritas, parar MinIO por janela breve e arquivar volume completo; religar antes do upload | Diário e antes de manutenção |
| Projeto e configurações | Arquivo privado com Compose, código e .env; excluir Git, ambientes virtuais e logs dispensáveis | Diário e antes de mudança |
| Imagem local do MinIO | docker image save; compactar e validar arquivo | Incluída em cada execução |
| Automação | Arquivar scripts administrativos, service, timer e drop-in de retenção | Incluída em cada execução |

Agendamento ativo: execução às 03h, America/Fortaleza, com Persistent=false. Se o servidor estiver desligado no horário, não há execução compensatória automática ao ligar; realizar backup manual quando necessário. Retenção: uma execução por dia nos sete dias com cópias mais recentes, uma por semana nas quatro semanas anteriores com cópias e duas execuções locais completas. Diagnósticos e execuções incompletas são preservados e exigem avaliação manual para limpeza. Exclusões externas usam a lixeira, que pode continuar ocupando quota. RPO pretendido de 24h depende de execuções bem-sucedidas e acompanhamento; RTO ainda não medido.

A rotina usa serviço systemd com timer, independente de SSH, bloqueio contra concorrência, limites de tempo, logs no journal e tentativa de religar MinIO por trap e ExecStopPost. Não assumir que esses mecanismos garantem recuperação após perda de energia ou falha do Docker. Cada execução contém SHA256SUMS, arquivos de dados/configuração e SUCCESS enviado somente após comparação externa. O PostgreSQL é exportado ativo e o MinIO é parado apenas para arquivar seu volume; não há snapshot transacional conjunto entre os serviços. A pausa de escritas externas na janela deve ser coordenada.

### Consulta e execução pelo administrador

Na raiz do projeto no servidor:

```bash
sudo systemctl list-timers --all conecta-backup.timer
sudo systemctl show conecta-backup.service -p Result -p ExecMainStatus
sudo journalctl -u conecta-backup.service -n 60 --no-pager
sudo docker compose ps
# Disparo manual fora de ingestões/uploads ativos:
sudo systemctl start --no-block conecta-backup.service
```

O serviço oneshot fica inactive/dead após terminar; conferir Result=success, ExecMainStatus=0 e as mensagens BACKUP CONCLUÍDO e Retenção aplicada no journal. Confirmar também o horário da execução; resultado antigo não comprova que a execução diária ocorreu. Em falha, verificar journal e estado do MinIO; religá-lo pelo Compose se estiver parado antes de investigar nova tentativa. Não compartilhar logs sem saneamento. Nenhuma notificação externa de falha foi configurada.

Arquivos operacionais: /usr/local/sbin/conecta-backup; /usr/local/sbin/conecta-backup-retencao; /etc/systemd/system/conecta-backup.service; /etc/systemd/system/conecta-backup.timer; /etc/systemd/system/conecta-backup.service.d/retencao.conf. Scripts executados como root; não conceder escrita a outros usuários. O Compose e a configuração rclone usados pelo serviço pertencem ao administrador; restringir sua edição também é necessário.

### Recuperação e custódia

1. Recuperar acesso ao Google e reconstruir gdrive/backup_crypt com credenciais e senhas guardadas fora do servidor. Validar descriptografia antes de depender da cópia.
2. Baixar uma execução completa com SUCCESS para diretório privado e validar SHA256SUMS. Não restaurar diretamente sobre produção.
3. Extrair projeto/configurações em área isolada; preservar .env e permissões. Importar imagem local do MinIO, se necessário, e manter versões compatíveis.
4. Restaurar postgres.sql em PostgreSQL temporário sem rede/portas e conferir tabelas; extrair volume MinIO em volume temporário e iniciar instância isolada. Validar objetos e funcionalidade do Airflow antes de promover a recuperação.
5. Recuperar automacao.tar.gz primeiro em área temporária; revisar caminhos e arquivos antes de instalar scripts/unidades. Executar daemon-reload e novo backup manual antes de habilitar timer em servidor reconstruído.
6. Só substituir produção em janela coordenada após validação e com cópia do estado anterior. Guardar tempo de recuperação e resultado saneado no vault.

Guardar senhas de crypt e salt fora do servidor, em gerenciador privado, e testar reconstrução da configuração a partir delas. Proteger rclone.conf com permissão 600 e diretório 700. Criptografia do remoto não cifra automaticamente os arquivos locais. A posse de rclone.conf pode permitir acesso e descriptografia; não tratá-lo como arquivo público.

## Evidências relatadas em 2026-12-10

| Teste | Resultado observado | Limite |
| --- | --- | --- |
| Arquivo sintético via crypt | Envio, download e comparação OK | Não testa os serviços |
| Primeira tentativa completa | postgres.sql vazio; serviços ficaram parados; nenhum envio | Execução falhou; causa não confirmada |
| Recuperação operacional | Airflow e MinIO religados; SELECT 1 retornou 1 | Servidor não havia reiniciado; uptime desde 06/12 |
| Exportação PostgreSQL corrigida | 135.386 bytes | Exportação com serviços ativos |
| PostgreSQL externo | Envio e comparação após download OK | Cópia individual, sem ponto consistente comum com MinIO |
| Restauração PostgreSQL isolada | SQL sem erros; 73 tabelas públicas no banco airflow | Não valida funcionamento completo do Airflow |
| MinIO externo | Arquivo de aproximadamente 1,636 MiB; zero diferenças | Corrigida propriedade do arquivo criado por sudo |
| MinIO restaurado isoladamente | lake-dev e lake-prod presentes; endpoint ready respondeu | Não validou leitura de objetos via API |
| Projeto e imagem externos | Três arquivos conferidos sem diferenças | Inclui manifesto SHA256SUMS |
| Recuperação de projeto/imagem | SHA256 OK; compose.yaml e .env presentes; gzip válido | Não houve importação da imagem nem implantação completa |
| Serviço systemd, execução 20261210T100344Z | Result=success, ExecMainStatus=0; cinco arquivos comparados, zero diferenças; marcador SUCCESS enviado; aproximadamente 34 segundos e pico de 111,4 MB de memória | Início manual; timer e retenção não implementados; recuperação em falha ainda não testada |
| Teste integrado 20261210T102820Z | Seis arquivos comparados, zero diferenças; automacao.tar.gz incluído; backup e retenção concluídos; systemd terminou com sucesso em aproximadamente 40 segundos, pico de 127,8 MB | Disparo manual; funcionamento por perda de energia e recuperação funcional completa não testados |
| Retenção integrada | Retirou 20261210T100344Z do destino ativo do Drive e manteve 20261210T102820Z; ambas preservadas localmente | Mesma data: guarda a execução mais recente; lixeira do Google não foi inspecionada |

Identificadores de cópia, sem credenciais: 20261210-diagnostico-postgres, minio-20261210T095016Z e config-20261210T095235Z. As três cópias foram obtidas em momentos diferentes; não constituem snapshot transacional conjunto.

## Decisão e validação

Estado proposto para o procedimento completo. Em 2026-12-10, DE - Jaime confirmou nesta conversa concordância com backup diário às 03h, retenção externa de 7 diários e 4 semanais, 2 execuções locais completas e manutenção aos domingos às 09h, no horário de Fortaleza. Essa aprovação se refere à política operacional; não comprova implementação ou aceite dos testes pendentes. Google Drive foi escolhido por Jaime como destino.

Situação atual: publicação OAuth e renovação informadas por Jaime; acesso externo confirmado; timer ativo; backup e retenção integrados testados manualmente. Próxima execução prevista: 2026-12-11 às 03h de Fortaleza. Pendências de robustez: observar primeiro disparo diário; testar recuperação em falha; reconstruir configuração crypt usando material externo; validar leitura de objeto no MinIO restaurado e funcionalidade do Airflow; medir recuperação completa. Não são requisitos adicionais do texto original da task documental, mas limites dos testes executados.

A task documental está pronta para revisão humana, separadamente das pendências de robustez. O agendamento está ativo; a primeira execução pelo timer e a continuidade operacional sob falha ainda não foram comprovadas.

Evolução da retenção: a simulação inicial manteve a única cópia; o teste integrado seguinte retirou a cópia mais antiga do mesmo dia conforme regra aprovada. O drop-in ExecStartPost só executa após sucesso do script de backup; se a retenção falhar, o serviço fica com falha mesmo que a cópia tenha sido concluída. O log distingue as etapas.

OAuth e timer: Jaime confirmou publicação do app e renovação da autorização; a listagem pelo remoto criptografado retornou as quatro pastas então existentes sem erro. A saída list-timers indicou próxima execução em 2026-12-11 06:00 UTC, equivalente a 03:00 America/Fortaleza. MinIO apareceu healthy antes do teste integrado. Não é possível inferir duração futura do token apenas pela listagem bem-sucedida.

Publicação confirmada em 2026-12-10: a execução GitHub Actions 48522268734 terminou com conclusion=success. As duas páginas foram abertas e seus conteúdos conferidos no navegador: https://jaimejrs.github.io/modern-pipeline-contratos-ce/ e https://jaimejrs.github.io/modern-pipeline-contratos-ce/privacy.html. Commit de publicação: 89be3063f7527f196a29f95be6425a8ddad120d2. Não foram publicados arquivos de backup, tokens ou configurações privadas.

Jaime autorizou explicitamente publicar a página do aplicativo e a política de privacidade, com o contato de suporte informado por ele. Foram enviados index.html, privacy.html e .nojekyll à branch exclusiva docs/eng-backup-pages; GitHub Pages configurado para a raiz dessa branch, sem alteração na main. As páginas descrevem o escopo drive.file. O texto da política publicado antes do teste integrado informa retenção em implantação; ajustar essa frase em revisão posterior ao aceite operacional.

## Notas afetadas

[[US-01 - Servidor e acesso da equipe]] · [[US-02 - MinIO e Airflow]] · [[Registro de decisões e evidências]].

## Histórico de alterações

| Data | Papel / Autor | Apoio IA | O que mudou |
| --- | --- | --- | --- |
| 2026-12-10 | DE - Jaime | ChatGPT | Registrou proposta operacional, testes relatados e pendências de automação e aceite. |
| 2026-12-10 | DE - Jaime | ChatGPT | Aprovou frequências, horários e retenção; manteve pendente a implementação e o aceite técnico completo. |
| 2026-12-10 | DE - Jaime | ChatGPT | Informou sucesso do backup manual pelo systemd, com logs e resultado do serviço; agendamento continua pendente. |
| 2026-12-10 | DE - Jaime | ChatGPT | Autorizou publicação das páginas OAuth; GitHub Pages ativado em branch exclusiva e timer informado como criado. |
| 2026-12-10 | DE - Jaime | ChatGPT | Confirmou publicação e renovação OAuth, acesso aos backups e ativação do timer diário; MinIO saudável. |
| 2026-12-10 | DE - Jaime | ChatGPT | Instalou retenção como ExecStartPost; simulação e aplicação preservaram a única cópia completa. |
| 2026-12-10 | DE - Jaime | ChatGPT | Concluiu teste integrado, preservou automação no backup e validou retenção da cópia mais recente do dia. |
