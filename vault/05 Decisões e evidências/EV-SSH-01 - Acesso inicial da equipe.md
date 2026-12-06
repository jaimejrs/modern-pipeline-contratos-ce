---
id: "EV-SSH-01"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-06"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-06"
ultimo_resumo: "Registrou teste de SSH por chave e VS Code Remote-SSH do administrador."
apoio_ia: "ChatGPT"
resumo: "Validação parcial de acesso individual ao servidor na US-01."
tags:
  - "projeto/conecta-bi"
  - "tema/evidencia"
  - "area/engenharia"
historias:
  - "[[US-01 - Servidor e acesso da equipe]]"
responsaveis:
  - "Engenharia de Dados"
fontes:
  - "[[product_backlog_building]]"
  - "[[infraestrutura_colaborativa_e_dataops]]"
---

# EV-SSH-01 - Acesso inicial da equipe

## Execução

Em 2026-12-06, Jaime informou que gerou uma chave SSH pessoal protegida por frase de acesso no Windows, cadastrou a chave pública na conta Linux `jaime`, entrou por SSH com autenticação exclusivamente por chave e conectou o VS Code Remote-SSH ao servidor Ubuntu. Não há chave, frase de acesso, senha ou IP privado neste registro.

## Recorte e método

O critério de aceite da [[US-01 - Servidor e acesso da equipe]] exige acesso SSH dos três integrantes com contas Linux isoladas. As contas `renan` e `felipe` foram criadas sem senha, e Jaime enviou convites individuais de compartilhamento da máquina pelo Tailscale. Ainda faltam os aceites, o cadastro das chaves públicas correspondentes e os testes de login de Renan e Felipe.

| Papel | Esperado | Observado | Interpretação |
| --- | --- | --- | --- |
| Engenharia de Dados | SSH individual e VS Code | Acesso confirmado por Jaime | Parcialmente atendido |
| Análise de Dados | SSH individual | Pendente | Não testado |
| BI | SSH individual | Pendente | Não testado |

## Conclusão

Evidência parcial baseada no relato de Jaime. A US-01 não está concluída até que Renan e Felipe confirmem o acesso com suas próprias contas. Revisão humana formal do aceite pendente.
