# Sincronização da main no Ubuntu

A cópia de consulta fica em `/opt/projeto-contratos-prod/atual`. O timer do systemd verifica a branch `main` pública pelo HTTPS do GitHub a cada cinco minutos, com acesso de leitura. O nome do diretório segue o planejamento da US-13. Os arquivos sincronizados não entram em execução automaticamente. A ativação de DAGs, contêineres, dbt e publicação Delta será uma etapa posterior.

## Instalar e verificar

Na raiz da revisão conferida, no terminal remoto do Ubuntu, execute uma vez.

```bash
sudo bash sincronizacao/instalar.sh
```

O instalador cria a conta de sistema `conecta-sync`, o diretório isolado, o serviço e o timer. Se já existir um diretório de outra instalação, o script para e o preserva. O script também reaplica [a instalação do monitor](../monitoramento/README.md), reiniciando os serviços do painel para carregar a nova aba. Os dados do monitor ficam em seu diretório de estado. O servidor precisa das três contas Linux do monitor, do Git, do Docker e de acesso HTTPS ao GitHub.

Aguarde `PAINEL_OK` e `SINCRONIZACAO_OK` com o SHA. Recarregue a página do monitor pelo túnel habitual. A aba **Deploy e sincronização** mostra a versão remota consultada, a versão no diretório isolado, os commits pendentes, a duração e o resultado das verificações. O histórico aparece para todos os usuários autorizados do painel. Após o próximo ciclo, confira uma segunda leitura. Se a main não mudou, o estado esperado é **Em dia**.

```bash
systemctl list-timers conecta-sync.timer
readlink /opt/projeto-contratos-prod/atual
sudo journalctl -u conecta-sync.service -n 12 --no-pager
```

O serviço termina após cada verificação. É normal encontrá-lo inativo entre as consultas. Para antecipar uma leitura, execute `sudo systemctl start conecta-sync.service`.

## Funcionamento

- O programa instalado em `/usr/local/lib/conecta-sync` baixa apenas a referência da main e seu histórico em um repositório Git separado. Não exige token, chave de escrita ou runner. Ele acompanha a main publicada. As regras de PR e CI ficam no GitHub.
- O bloqueio local impede execuções sobrepostas. Uma atualização exige que a cópia esteja limpa, inclusive de arquivos ignorados, e que o commit atual seja ancestral da nova versão. Uma versão candidata é preparada em `versoes/<sha>`. A verificação confere o SHA, o estado do Git e a presença de README, Compose e Dockerfile. A troca do link `atual` é atômica. Os testes de aplicação continuam no CI.
- Mantêm-se as duas versões mais recentes. A limpeza preserva cópias alteradas. As pastas individuais, os arquivos de ambiente, o estado do Airflow e os volumes do Docker ficam fora desse diretório. Não trabalhe diretamente na cópia isolada.
- O histórico SQLite em `/opt/projeto-contratos-prod/historico.sqlite` registra 30 dias e preserva as duas últimas atualizações. Cada evento contém horário, SHAs, duração, quantidade pendente após a consulta, estado e motivo padronizado. Não persiste credenciais, saídas de comandos ou mensagens dos commits. O monitor lê o histórico em modo de leitura. Após 11 minutos sem registros, a aba alerta sobre atraso.
- Ao perder a conexão, a cópia atual continua disponível. A tentativa seguinte ocorre no próximo ciclo. Uma divergência de histórico ou alteração local exige investigação. Verifique o estado pelo painel e pelo journal. Quando o erro ocorrer antes da gravação no banco, consulte o journal.
- Alterações no próprio serviço, no monitor ou nos respectivos instaladores exigem reaplicação do instalador a partir da revisão conferida. O código baixado pelo timer jamais é executado como administrador pelo sincronizador.

## Restauração e suspensão

Para voltar à cópia anterior depois de duas atualizações bem-sucedidas, use o comando abaixo. O painel continua consultando a main e mostra o atraso. O marcador `pausado` impede a reaplicação no ciclo seguinte.

```bash
sudo -u conecta-sync /usr/bin/python3 -I /usr/local/lib/conecta-sync/sincronizar.py restaurar
```

Após corrigir a causa na main, retome a atualização com o comando abaixo.

```bash
sudo -u conecta-sync /usr/bin/python3 -I /usr/local/lib/conecta-sync/sincronizar.py retomar
```

Para interromper as verificações futuras e preservar a cópia e o histórico, use `sudo systemctl disable --now conecta-sync.timer`. Para reativar o agendamento, use `sudo systemctl enable --now conecta-sync.timer`.

## Testes no Linux

```bash
python3 -m unittest discover -s tests -p test_sincronizacao.py -v
systemd-analyze verify sincronizacao/conecta-sync.service sincronizacao/conecta-sync.timer
```
