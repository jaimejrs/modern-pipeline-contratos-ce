# Monitor de recursos do Conecta BI

Esta versão acompanha o Ubuntu e os cinco serviços permanentes do [Compose](../compose.yaml). A tela **Execuções** compara tempo e memória de comandos medidos no servidor. O Metabase é opcional e roda no computador de administração para preservar a RAM da modelagem.

## Deploy e sincronização

A quinta aba consulta o [histórico da sincronização da main](../sincronizacao/README.md). Todos os perfis veem os mesmos dados operacionais do repositório. A versão identificada é a da cópia isolada. O painel funciona mesmo sem a instalação do sincronizador.

## Instalação no servidor

O instalador foi preparado para o Ubuntu do projeto, com systemd, cgroup v2, Docker em `/usr/bin/docker`, Python 3 com SQLite, curl e as três [contas Linux](../docs/acesso-servidor-guia-tecnico-jaime.md). Ele copia os arquivos para diretórios do sistema e ativa apenas os serviços do monitor. Não lê o arquivo de ambiente do projeto, não recria contêineres e mantém os limites da carga inalterados.

Na raiz de uma cópia revisada do projeto, execute como Jaime.

```bash
sudo bash monitoramento/instalar.sh
```

O resultado esperado é `PAINEL_OK` seguido dos estados das sessões e dos serviços. Isso confirma acesso à API local. Confira se os cinco serviços têm números após duas amostras. O inventário usa o projeto Compose `modern-pipeline-contratos-ce`. Se aparecer “sem inventário”, confira `sudo docker compose ls` e o serviço de inventário. Se o nome for diferente, ajuste `PROJETO` em [conecta-inventario.service](conecta-inventario.service) antes de instalar novamente. O instalador pode ser repetido com o mesmo esquema.

### Acesso no Windows

Abra outra janela do PowerShell e mantenha o túnel ativo.

```powershell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8787:/run/conecta-monitor/painel.sock jaime@conecta-bi
```

Acesse [http://127.0.0.1:8787](http://127.0.0.1:8787) na mesma máquina. Encerre o túnel com Ctrl+C ao terminar. Cada integrante usa o próprio login SSH e o apelido ou endereço Tailscale correspondente. O servidor SSH deve permitir encaminhamento para socket Unix. A porta local dá acesso ao perfil do dono do túnel enquanto ele estiver aberto, inclusive para outros processos no mesmo computador. Não a compartilhe.

| Acesso | Servidor e serviços | Sessões e execuções individuais | Exportação |
| --- | --- | --- | --- |
| jaime | Sim | Todas as contas configuradas | Sim |
| renan, felipe | Sim | Somente a própria conta | Não |
| Demais contas | Não | Não | Não |

O serviço identifica o UID Linux pelo socket e filtra os dados no SQL. O primeiro login em `ExecStart` é o administrador. Os demais são participantes. Esses perfis não restringem quem tem privilégios de administrador no host. As medições individuais servem ao diagnóstico técnico. Não use os dados como registro de auditoria, pois os participantes podem reportar métricas da própria conta. Avise a equipe antes de ativar a coleta.

## Primeira verificação com DuckDB

Use a cópia que possui a pasta de monitoramento para localizar o ensaio. Execute o Docker dentro do diretório original do Compose para reutilizar a configuração do servidor. O ensaio agrupa um milhão de inteiros gerados em memória. Não acessa buckets nem dados do projeto.

```bash
ensaio="$PWD/monitoramento/ensaio.py"
cd ~/modern-pipeline-contratos-ce
sudo -v
for n in 1 2; do
  conecta-medir --scheduler --carga teste --duckdb "$n" --limite-mib 128 duckdb -- \
    /opt/airflow/dbt-venv/bin/python - "$n" < "$ensaio"
done
```

Espere duas linhas com `DUCKDB_OK`. Em **Execuções**, filtre DuckDB e confira dois registros com saída 0 e RSS positivo. O ensaio verifica o caminho das métricas. Para decidir o paralelismo da Silver, use a consulta original com a mesma entrada e separe execuções simultâneas.

### Operação com dbt, DuckDB e Delta

No ambiente isolado em que o analista já executa o modelo, anteponha `conecta-medir` ao comando habitual. O exemplo executa um build e grava no destino de desenvolvimento do perfil dbt. Use-o apenas no projeto e no destino apropriados.

```bash
conecta-medir --carga silver --dbt 1 dbt -- dbt build --threads 1 --profiles-dir .
```

O programa depois de `--` recebe os argumentos e a entrada padrão. Para scripts de Jaime que já rodam no scheduler, use o formato abaixo a partir da raiz do Compose.

```bash
conecta-medir --scheduler --carga bronze duckdb -- \
  /opt/airflow/dbt-venv/bin/python - < ~/capacidade_bronze.py
```

- O comando externo roda com o usuário conectado. A opção `--scheduler` usa sudo apenas para o Docker e mede o processo dentro do contêiner. Ela exige as permissões que o usuário já possui. Não conceda acesso ao Docker apenas para visualizar o painel.
- O programa pode ser `dbt`, `duckdb`, `delta` ou `ingestao`. A carga pode ser `raw`, `bronze`, `silver`, `gold`, `teste` ou `outra`. Atribua um único rótulo a cada execução. Um comando dbt com DuckDB embutido gera uma medição conjunta.
- `--dbt`, `--duckdb` e `--limite-mib` são metadados declarados. Não mudam a configuração do processo. Marque apenas valores conhecidos. Confira as threads e o limite do DuckDB na mesma conexão da consulta. Um limite de 2 GB decimais corresponde a aproximadamente 1.907 MiB.
- A medição registra horário de conclusão, duração de parede, segundos de CPU, maior RSS entre processos aguardados e código de saída. Terminar o próprio medidor à força pode impedir o envio. Se o envio falhar, o comando mantém o seu código de saída.
- Trabalhos sem `conecta-medir` aparecem no consumo do grupo da sessão ou do serviço compartilhado. O painel não atribui uma DAG, requisição S3 ou consulta a uma pessoa apenas pelo UID do contêiner. A tela de execuções mostra as últimas 500 no período e sinaliza o corte.

```sql
SELECT
    current_setting('threads') AS threads_duckdb,
    current_setting('memory_limit') AS limite_duckdb,
    current_setting('max_temp_directory_size') AS limite_temporarios
```

### Como investigar um erro de memória

1. Anote a hora do erro. Use **Visão geral** para localizar a menor RAM disponível, crescimento de swap e pressão de memória. O aviso abaixo de 1 GiB é um sinal para investigação.
2. Em **Serviços**, selecione o scheduler e compare o período com **Usuários**. Sessões Linux incluem terminais, VS Code e outras atividades da conta. Em **Execuções**, confira o RSS e a saída. Não some os valores dessas telas, pois há sobreposição e os picos podem ter ocorrido em instantes diferentes.
3. Compare a mensagem de erro saneada do DuckDB com o contador de processos encerrados pelo Linux. Um limite interno pode gerar erro com RAM disponível e sem mortes por OOM. O código 137, sozinho, não prova falta de RAM.
4. Mantenha uma thread como referência. Só depois de verificar folga, compare uma única mudança por vez com a mesma entrada, limite e nível de concorrência em desenvolvimento. Compare a mediana de várias repetições bem-sucedidas junto com as falhas, os picos e a menor folga. O painel não controla recursos nem dispara reexecuções.

## Metabase opcional no computador do administrador

A integração cria **nove cartões** para as últimas 24 horas até a amostra mais recente de uma cópia SQLite. A tela do túnel é a opção ao vivo. O Metabase local acessa a cópia inteira com todas as contas. Restrinja a fonte e a coleção ao administrador, inclusive no grupo geral. As permissões do painel por SSH não se propagam para o Metabase.

1. No Windows, com Python 3.11+ e SSH, use a cópia do repositório que contém esta pasta e rode `py .\monitoramento\metabase.py atualizar`. A exportação usa SSH, confere a integridade da cópia e valida o SQL antes de atualizar `$HOME\.conecta-bi\monitor.sqlite`. Mantenha a pasta privada e fora do Git.
2. Em um [Metabase autohospedado](https://www.metabase.com/docs/latest/installation-and-operation/installing-metabase) no mesmo computador, em `127.0.0.1:3000`, adicione uma fonte [SQLite](https://www.metabase.com/docs/latest/databases/connections/sqlite) com o caminho absoluto informado pelo comando. Se usar Docker, monte só essa pasta em modo leitura e informe o caminho dentro do contêiner. O arquivo é fonte de análise. O banco de aplicação do Metabase é independente.
3. Crie uma coleção vazia de acesso restrito. Verifique as permissões da fonte, incluindo consultas nativas. Separe os IDs da fonte e da coleção pelas URLs no Metabase. Crie uma [chave de API](https://www.metabase.com/docs/latest/people-and-groups/api-keys) com os acessos necessários. A chave é solicitada sem eco no terminal.
4. Execute uma vez o bloco abaixo. O script exibe a URL do painel. O script interrompe a publicação se encontrar itens na coleção. Em caso de falha parcial, confira os itens criados antes de tentar novamente. Não há exclusão automática.

```powershell
$banco = Read-Host 'ID da fonte SQLite'
$colecao = Read-Host 'ID da coleção restrita vazia'
py .\monitoramento\metabase.py publicar --banco $banco --colecao $colecao
```

Para renovar os dados, repita apenas `py .\monitoramento\metabase.py atualizar` e atualize o painel. A cópia local permanece até a atualização ou remoção pelo administrador. Nenhuma chave deve ser enviada ao chat ou gravada no repositório.

## Administração

O timer de inventário executa `docker ps` a cada 45 segundos e grava somente ID, serviço e estado no host. O coletor usa um usuário dinâmico sem acesso ao socket Docker. Lê `/proc` e cgroups v2 a cada 10 segundos. O banco privado mantém sete dias com limpeza horária. As amostras podem perder picos rápidos. CPU e OOM precisam de duas leituras no mesmo grupo. As curvas exibem máximos por intervalo e o contador OOM soma as diferenças. Uma lacuna de medição fica sem valor.

A RAM em uso é o total menos `MemAvailable`. A pressão é o percentual PSI `some avg10`. Cada grupo usa `memory.current` com cache, `memory.max`, `memory.swap.current`, `cpu.stat` em proporção à capacidade do servidor e `memory.events` para OOM. O teto local pode ser ilimitado. Um limite ancestral ainda pode se aplicar. O disco medido é a raiz do Ubuntu. MinIO compartilha essa leitura quando seu volume fica no mesmo dispositivo. Não há coleta de conteúdo de objetos, argumentos, segredos ou logs da carga.

```bash
systemctl status conecta-monitor.service conecta-inventario.timer
systemctl show conecta-monitor.service -p MemoryCurrent -p MemoryPeak -p CPUUsageNSec
sudo journalctl -u conecta-monitor.service -u conecta-inventario.service -n 30 --no-pager
```

O serviço do painel usa `MemoryMax=128M` e `CPUQuota=30%` de um núcleo. Para suspender a coleta e o acesso mantendo o histórico no servidor, execute o comando abaixo. O timer de inventário é independente do Docker do projeto.

```bash
sudo systemctl disable --now conecta-inventario.timer conecta-monitor.service
```

## Testes e referências

Na raiz do repositório no Linux, rode `python3 -m unittest discover -s tests -p test_monitoramento.py -v`. Os testes não dependem do servidor. As referências são [cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html), [recursos por processo](https://man7.org/linux/man-pages/man2/getrusage.2.html), [OOM no DuckDB](https://duckdb.org/docs/lts/guides/troubleshooting/oom_errors), [encaminhamento SSH](https://man.openbsd.org/ssh.1), [identidade no socket Unix](https://man7.org/linux/man-pages/man7/unix.7.html) e [provisionamento do Metabase](https://www.metabase.com/articles/set-up-metabase-from-code-with-the-api).

## Captura de referência

![Painel de recursos do servidor em execução, com RAM, CPU, swap, disco e serviços](imagens/painel-recursos-servidor-2026-12-27.webp)

Captura fornecida pela equipe em 27/12/2026. Mostra uma leitura pontual do servidor e pode ilustrar a documentação e os slides. Para análise de tendência, utilize as séries históricas do painel.
