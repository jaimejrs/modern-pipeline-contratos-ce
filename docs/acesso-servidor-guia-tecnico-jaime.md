# Guia técnico do Jaime: acesso ao servidor

Referência de administração para Jaime (Engenharia de Dados). O guia curto
para compartilhar com Renan e Felipe está em
[Entrar no servidor Conecta BI pelo VS Code](acesso-servidor-tailscale-vscode.md).

Guia detalhado para Jaime (Engenharia de Dados), Renan (Análise de Dados) e Felipe (BI).
O servidor é Ubuntu Server e atende pelo endereço privado que o administrador
informará individualmente. Cada integrante usa **sua própria conta Tailscale e sua
própria conta Linux**. Os passos do participante são feitos no Windows, exceto
quando o texto indicar **administrador do servidor**.

> Situação em 2026-12-05: `jaime` já acessa o servidor por SSH; as contas Linux
> `renan` e `felipe` foram criadas sem senha. A liberação dessas contas depende
> das chaves públicas pessoais e do acesso Tailscale de cada integrante. O
> acesso deles ainda não foi testado.

## 1. O que cada pessoa precisa

- Windows 10 ou 11 com conexão à internet e permissão para instalar aplicativos.
- [Tailscale para Windows](https://tailscale.com/download/windows).
- [Visual Studio Code](https://code.visualstudio.com/download) e extensão
  **Remote - SSH**, da Microsoft (`ms-vscode-remote.remote-ssh`).
- Cliente OpenSSH do Windows: no PowerShell, `ssh -V` deve mostrar uma versão.
- Sua própria conta Tailscale, acesso ao servidor `conecta-bi` concedido pelo
  administrador e sua chave pública cadastrada na conta Linux correta.

| Integrante | Usuário Linux | Pasta pessoal no servidor |
| --- | --- | --- |
| Jaime | `jaime` | `/home/jaime` |
| Renan | `renan` | `/home/renan` |
| Felipe | `felipe` | `/home/felipe` |

## 2. Administrador: conceder acesso à rede Tailscale

**Opção recomendada para este servidor:** compartilhar somente a máquina
`conecta-bi` com Renan e Felipe, mantendo as contas Tailscale individuais.
Na [página Machines do Tailscale](https://login.tailscale.com/admin/machines),
encontre `conecta-bi`, abra o menu `⋯` → **Share**, escolha **Share by email**
e envie um convite individual para cada pessoa. Cada destinatário abre o link,
entra na própria conta Tailscale e aceita o compartilhamento. Os links de
convite são sensíveis e não devem ser publicados no Git ou em grupos abertos.

O Tailscale também permite convidar usuários para o tailnet inteiro em
**Users → Invite external users**. Nesse caso, atribua o papel **Member** e
revise as regras de acesso, pois a política padrão pode permitir alcançar
outros dispositivos da rede. O compartilhamento de uma máquina limita o
escopo ao servidor. Uma política de acesso personalizada em qualquer dos
tailnets pode exigir ajustes adicionais.

O administrador confirma na página **Machines → conecta-bi → Share** que
cada convite foi aceito. Nenhuma porta precisa ser redirecionada no roteador.

## 3. Participante: instalar e entrar no Tailscale

1. Baixe o instalador na [página oficial](https://tailscale.com/download/windows)
   e execute-o no Windows.
2. Procure o ícone do Tailscale na área de notificação, ao lado do relógio
   (seta `^` se estiver oculto). Abra o menu e escolha **Log in**.
3. Entre com **sua própria conta**, a mesma que aceitou o convite para a
   máquina. Espere o aplicativo indicar que está conectado.
4. No PowerShell do **Windows**, teste se a porta SSH do servidor responde:

   ```powershell
   $serverIp = 'COLE_AQUI_O_IP_TAILSCALE_DO_SERVIDOR'
   Test-NetConnection $serverIp -Port 22
   ```

   O esperado é `TcpTestSucceeded : True`. Isso verifica a rede, ainda não a
   autorização da chave SSH. Em alguns compartilhamentos o endereço do
   servidor pode ser diferente no tailnet do destinatário; nesse caso, use o
   IP exibido para `conecta-bi` no aplicativo Tailscale dele.

O aplicativo gráfico basta para entrar. Se `tailscale` não for reconhecido no
PowerShell, isso não indica falha da rede; continue com o ícone do aplicativo
e com `Test-NetConnection`.

## 4. Participante: criar uma chave SSH própria no Windows

No PowerShell **local**, verifique primeiro se já há uma chave específica do
projeto:

```powershell
$keyPath = Join-Path $env:USERPROFILE '.ssh\conecta_bi_ed25519'
Test-Path $keyPath
```

Se o resultado for `False`, crie uma chave e escolha uma frase de proteção
quando solicitado:

```powershell
New-Item -ItemType Directory -Force (Split-Path $keyPath) | Out-Null
ssh-keygen -t ed25519 -a 64 -f $keyPath -C "conecta-bi-$env:USERNAME"
```

Se o resultado for `True`, **não sobrescreva** a chave: utilize o arquivo
existente. Há dois arquivos: `conecta_bi_ed25519` (chave **privada**, fica
somente no seu computador) e `conecta_bi_ed25519.pub` (chave **pública**).
Mostre a pública e envie a linha completa, começando com `ssh-ed25519`, ao
administrador por um canal combinado pela equipe:

```powershell
Get-Content "$keyPath.pub"
```

Nunca envie a chave privada, a frase de proteção ou arquivos `.env`.

## 5. Administrador: cadastrar as chaves públicas no Ubuntu

Confirme a identidade de quem enviou cada chave pública. Acesse o servidor
como `jaime` e prepare as pastas; essas contas já foram criadas:

```bash
sudo install -d -m 700 -o renan -g renan /home/renan/.ssh
sudo install -d -m 700 -o felipe -g felipe /home/felipe/.ssh
```

Para cada pessoa, abra o arquivo correspondente com `sudo nano` e cole
**somente a chave pública dela**, em uma linha, sem texto adicional:

```bash
sudo nano /home/renan/.ssh/authorized_keys
sudo nano /home/felipe/.ssh/authorized_keys
```

No `nano`, salve com `Ctrl+O`, `Enter` e saia com `Ctrl+X`. Ajuste proprietário
e permissões:

```bash
sudo chown renan:renan /home/renan/.ssh/authorized_keys
sudo chown felipe:felipe /home/felipe/.ssh/authorized_keys
sudo chmod 600 /home/renan/.ssh/authorized_keys /home/felipe/.ssh/authorized_keys
```

Não coloque a chave de um integrante no arquivo da conta do outro. Esses
usuários não têm `sudo` nem acesso ao `.env` do serviço. Antes de qualquer
mudança para desativar login por senha no SSH, teste o acesso por chave de
todos os integrantes, inclusive Jaime.

## 6. Participante: testar SSH no PowerShell

Troque `<seu_usuario_linux>` por `renan` ou `felipe` (Jaime usa `jaime`) e
use o IP apresentado pelo Tailscale:

```powershell
$keyPath = Join-Path $env:USERPROFILE '.ssh\conecta_bi_ed25519'
$serverIp = 'COLE_AQUI_O_IP_TAILSCALE_DO_SERVIDOR'
ssh -i $keyPath "<seu_usuario_linux>@$serverIp"
```

Na primeira conexão, o SSH mostra a identidade criptográfica do servidor.
Peça ao administrador para conferir a impressão digital com:

```bash
sudo ssh-keygen -l -f /etc/ssh/ssh_host_ed25519_key.pub
```

Aceite com `yes` apenas se ela coincidir. Digite a frase da **sua chave** se
solicitada. O prompt esperado é semelhante a `renan@conecta-bi:~$`. Teste:

```bash
whoami
hostname
pwd
```

Use `exit` para voltar ao prompt `PS C:\...>` do Windows. Os comandos Linux
são executados no prompt remoto; comandos com caminhos `C:\...` são executados
no PowerShell local.

## 7. Participante: configurar VS Code Remote-SSH

1. No VS Code, instale a extensão **Remote - SSH** da Microsoft.
2. Pressione `Ctrl+Shift+P` e escolha **Remote-SSH: Open SSH Configuration
   File...**. Selecione `C:\Users\<seu_usuario_windows>\.ssh\config`.
3. Acrescente a entrada abaixo. Ajuste `User` ao seu usuário Linux e
   `HostName` ao IP do servidor visto no seu Tailscale:

   ```sshconfig
   Host conecta-bi
   HostName COLE_AQUI_O_IP_TAILSCALE_DO_SERVIDOR
       User renan
       IdentityFile ~/.ssh/conecta_bi_ed25519
       IdentitiesOnly yes
   ```

4. Salve o arquivo. No PowerShell local, teste `ssh conecta-bi` e saia com
   `exit`. Se funcionar, volte ao VS Code.
5. Pressione `Ctrl+Shift+P` → **Remote-SSH: Connect to Host...** →
   **conecta-bi**. Escolha **Linux** se solicitado. Na primeira vez, o VS Code
   instala seus componentes no espaço do seu usuário no servidor; aguarde.
6. Confira o indicador `SSH: conecta-bi` no canto inferior esquerdo e abra
   **File → Open Folder...**.

O repositório já existe em `/home/jaime/modern-pipeline-contratos-ce`, que é
o checkout de administração. Renan e Felipe devem trabalhar em clones nas
próprias pastas, sem alterar esse checkout ou o `.env` do servidor:

```bash
cd ~
git clone https://github.com/jaimejrs/modern-pipeline-contratos-ce.git
```

No VS Code remoto, abra `/home/renan/modern-pipeline-contratos-ce` ou
`/home/felipe/modern-pipeline-contratos-ce`, conforme sua conta. Use o terminal
integrado para `git status`, criar sua branch conforme `AGENTS.md` e executar
as validações do projeto. O clone público permite leitura; permissões de push
no GitHub dependem de convite separado do proprietário do repositório.

As extensões de código instaladas na máquina local podem precisar de
**Install in SSH: conecta-bi** para funcionar sobre os arquivos remotos.
Ao terminar, use **File → Close Remote Connection** ou feche a janela.

## 8. Interfaces do projeto pela rede privada

Com Tailscale conectado e autorização da aplicação, o navegador pode abrir:

| Serviço | Endereço | Observação |
| --- | --- | --- |
| MinIO Console | `http://<IP_TAILSCALE_SERVIDOR>:9001` | Credenciais administradas separadamente; não reutilize a chave SSH. |
| Airflow | `http://<IP_TAILSCALE_SERVIDOR>:8080` | A interface tem login próprio; contas adicionais serão configuradas pela equipe. |

O endereço da API S3 é `http://<IP_TAILSCALE_SERVIDOR>:9000`. Os serviços usam HTTP
dentro da rede privada Tailscale. Não configure acesso público nem repasse
senhas de administração do MinIO/Airflow. A visualização de uma interface
não concede automaticamente acesso a ela.

## 9. Diagnóstico rápido

| Sintoma | Verificação |
| --- | --- |
| `tailscale` não reconhecido no PowerShell | Use o aplicativo da bandeja e `Test-NetConnection`; o CLI pode não estar no `PATH`. |
| `TcpTestSucceeded : False` | Confirme Tailscale conectado, convite aceito, IP correto e se o servidor está ligado; peça ao administrador para verificar as regras do tailnet. |
| `Permission denied (publickey)` | Confira `User`, `IdentityFile`, chave pública correta no `authorized_keys` e permissões `700`/`600`. |
| Aviso de host key alterada | Pare e peça ao administrador para verificar a chave do servidor antes de modificar `known_hosts`. |
| VS Code fica conectando | Teste `ssh conecta-bi` no PowerShell; no VS Code abra **Output → Remote - SSH** para o erro específico. |
| `Could not resolve hostname c` com `scp` | Você executou um caminho `C:\...` dentro da sessão Linux; saia com `exit` e rode `scp` no PowerShell do Windows. |
| Console web abre, mas login falha | SSH, Tailscale e credenciais do aplicativo são controles distintos; solicite sua conta do serviço ao administrador. |

## Fontes oficiais

- [Tailscale: instalar no Windows](https://tailscale.com/docs/install/windows)
- [Tailscale: compartilhar uma máquina](https://tailscale.com/docs/features/sharing)
- [Tailscale: convidar usuários ao tailnet](https://tailscale.com/docs/features/sharing/how-to/invite-any-user)
- [Microsoft: gerenciamento de chaves OpenSSH](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement)
- [VS Code: desenvolvimento remoto por SSH](https://code.visualstudio.com/docs/remote/ssh)
