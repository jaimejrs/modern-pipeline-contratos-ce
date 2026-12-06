# Entrar no servidor Conecta BI pelo VS Code

Este guia é para **Renan e Felipe**, no Windows. Jaime administra o servidor e
já enviou um convite do Tailscale para cada um. Cada pessoa usa sua própria
conta; não é necessário conhecer a senha do servidor.

Antes de começar, peça a Jaime **o IP Tailscale do servidor** e confira seu
usuário Linux:

| Pessoa | Usuário para entrar |
| --- | --- |
| Renan | `renan` |
| Felipe | `felipe` |

## 1. Aceite o convite e instale o Tailscale

Abra o convite recebido por e-mail para a máquina **conecta-bi**, entre com
sua própria conta Tailscale e aceite o compartilhamento. Instale o
[Tailscale para Windows](https://tailscale.com/download/windows). Abra o
aplicativo pelo ícone perto do relógio e faça login **com a mesma conta**
usada no convite. Deixe-o conectado.

## 2. Prepare sua chave de acesso

Abra o **PowerShell no seu Windows**. Se você já tem uma chave
`C:\Users\SEU_USUARIO\.ssh\id_ed25519.pub`, use a que existe e pule a
criação. Caso contrário, execute:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.ssh" | Out-Null
ssh-keygen -t ed25519
```

Pressione `Enter` para usar o local sugerido. Você pode escolher uma frase
para proteger a chave; ela será solicitada quando você se conectar. Se
aparecer a pergunta **Overwrite (y/n)?**, responda `n` e avise Jaime.

Copie sua **chave pública** com:

```powershell
Get-Content "$env:USERPROFILE\.ssh\id_ed25519.pub"
```

Envie a linha inteira que começa com `ssh-ed25519` **somente a Jaime**. Aguarde
ele confirmar o cadastro. O arquivo `id_ed25519` **sem `.pub`** é privado e
nunca deve ser enviado.

## 3. Teste a entrada pelo PowerShell

Depois da confirmação de Jaime, substitua `IP_DO_SERVIDOR` pelo IP que ele
informou e escolha **um** comando, conforme seu nome:

```powershell
ssh renan@IP_DO_SERVIDOR
```

```powershell
ssh felipe@IP_DO_SERVIDOR
```

Na primeira conexão, confira com Jaime a identidade do servidor antes de
responder `yes`. Se aparecer `renan@conecta-bi:~$` ou
`felipe@conecta-bi:~$`, funcionou. Digite `exit` para voltar ao PowerShell.

## 4. Entre pelo VS Code

Instale o [Visual Studio Code](https://code.visualstudio.com/download) e a
extensão **Remote - SSH** (Microsoft). Abra o VS Code e pressione
`Ctrl+Shift+P`:

1. Escolha **Remote-SSH: Add New SSH Host...**.
2. Digite o mesmo comando `ssh renan@IP_DO_SERVIDOR` ou
   `ssh felipe@IP_DO_SERVIDOR` que funcionou no passo anterior.
3. Escolha o arquivo de configuração SSH sugerido pelo VS Code.
4. Pressione `Ctrl+Shift+P` novamente → **Remote-SSH: Connect to Host...** →
   escolha o servidor adicionado. Se perguntar o sistema, selecione **Linux**.

Espere a primeira conexão terminar. O canto inferior esquerdo deve mostrar
`SSH: ...`. A partir daí, o terminal integrado do VS Code roda **no servidor**.

## 5. Abra seu projeto no servidor

No VS Code conectado, abra **Terminal → New Terminal** e execute:

```bash
cd ~
git clone https://github.com/jaimejrs/modern-pipeline-contratos-ce.git
```

Se o terminal disser que a pasta já existe, pule o clone. Em seguida, vá em
**File → Open Folder...** e escolha sua pasta:

- Renan: `/home/renan/modern-pipeline-contratos-ce`
- Felipe: `/home/felipe/modern-pipeline-contratos-ce`

Trabalhe no seu clone e siga o `AGENTS.md` para criar branches. Para encerrar,
use **File → Close Remote Connection**. O acesso para enviar código ao GitHub
é concedido separadamente por Jaime.

## Se algo falhar

- **Convite não aparece:** confirme que o Tailscale está conectado com a
  mesma conta que aceitou o e-mail.
- **SSH não conecta:** peça a Jaime para conferir o IP e o compartilhamento
  da máquina `conecta-bi`.
- **`Permission denied (publickey)`:** peça a Jaime para conferir se a chave
  pública foi cadastrada na sua conta Linux.
- **VS Code não conecta:** teste primeiro o comando `ssh` no PowerShell e
  envie a Jaime apenas a mensagem de erro, nunca sua chave privada.

Jaime tem um [guia técnico separado](acesso-servidor-guia-tecnico-jaime.md)
para instalar as chaves no Ubuntu e resolver problemas de administração.
