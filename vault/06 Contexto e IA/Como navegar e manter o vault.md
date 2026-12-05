---
id: "GUIA"
tipo: "guia"
estado: "orientacao"
resumo: "Navegação, taxonomia, busca nativa, modelos e atualização de contexto."
tags:
  - "projeto/conecta-bi"
  - "area/ia"
  - "area/gestao"
  - "tema/contexto"
fontes:
  - "[[polotica_e_guia_de_uso_de_ia]]"
---

# Como navegar e manter o vault

## Encontrar a nota certa

Use o alternador rápido para procurar pelo ID de uma história (por exemplo `US-10`), pelo título ou por um alias. Nos backlinks de um indicador, descubra as histórias, decisões e testes que o referenciam. Em [[Painel do projeto.base|Painel do projeto]], troque de visão para passar do planejamento às lacunas. As mesmas informações também são acessíveis por [[Backlog e fluxo no Jira]], [[Catálogo das seis perguntas]] e [[Registro de decisões e evidências]].

| Campo ou tag | Convenção do vault |
| --- | --- |
| `id`, `tipo`, `estado` | Identificador estável, classe da nota e situação. Uma história planejada e uma decisão aberta representam situações diferentes. |
| `resumo`, `fontes` | Texto curto para seleção de contexto e links de procedência. Consulte o localizador no corpo da nota. |
| `sprint`, `epico`, `responsaveis` | Relações usadas no backlog. Os papéis vêm do PBB. `insumos_sugeridos` indica uma dependência proposta para organizar o trabalho. |
| `projeto/conecta-bi`, `area/...`, `tema/...` | Projeto, domínio do trabalho e assunto transversal. Reutilize as tags existentes e mantenha o estado nas propriedades. |

## Buscas prontas

| Finalidade | Cole na busca do Obsidian |
| --- | --- |
| Histórias de Engenharia | `[tipo:historia] tag:#area/engenharia -path:"07 Modelos"` |
| Questões pendentes de BI | `[tipo:questao] [estado:aberto] tag:#area/bi -path:"07 Modelos"` |
| Notas que tratam de conciliação | `tag:#tema/conciliacao -path:"07 Modelos"` |
| Localizar ocorrências da chave de órgão ausente | `"sk_orgao" "-1" -path:"07 Modelos"` |

## Registrar sem perder a origem

1. Crie e nomeie a nova nota na pasta do assunto. Abra a paleta de comandos e escolha **Modelos → Inserir modelo** (Templates: Insert template). A pasta configurada é `07 Modelos`.
2. Preencha ID, estado e fonte. Inclua no corpo a página, seção, ID de história ou evidência. Para decisões, indique participantes e data. Para execução, identifique a versão e o resultado.
3. Atualize a ficha principal e inclua o vínculo de volta ao novo registro. Revise as notas que a citam nos backlinks. Para uma nova versão da fonte, preserve a versão anterior e documente a substituição em [[Fontes do projeto]].
4. Para IA, reutilize o contexto essencial, uma ficha de tarefa e as fontes mínimas. Se a política ou um contrato mudar, atualize o bloco canônico e os pacotes de texto que o resumem.

**Estados iniciais.** `documentado` descreve o que está nos documentos; `planejado` corresponde a uma entrega prevista; `aberto` identifica decisão pendente; `orientacao` indica texto editorial de uso; `exemplo-sintetico` identifica simulações. Para novos registros, use `rascunho`, `proposto`, `aprovado`, `resolvido` ou `verificado` conforme evidência. O Jira continua sendo o local definido para o andamento das tarefas.

Documentação do Obsidian · [Propriedades](https://help.obsidian.md/properties) · [Tags](https://help.obsidian.md/tags) · [Links internos](https://help.obsidian.md/links) · [Transclusões](https://help.obsidian.md/embeds) · [Busca](https://help.obsidian.md/plugins/search) · [Bases](https://help.obsidian.md/bases/syntax) · [Modelos](https://help.obsidian.md/plugins/templates).

## Modelos disponíveis

- [[Modelo - Decisão técnica]]
- [[Modelo - Evidência de validação]]
- [[Modelo - Review e retrospectiva]]
- [[Modelo - Sessão e passagem de contexto]]
- [[Modelo - História de produto]]
- [[Modelo - Indicador]]
- [[Modelo - Fonte de dados]]

Para habilitar as visões e os modelos manualmente, abra as configurações de plugins nativos e ative Bases, Busca, Backlinks e Modelos. Para abrir este vault em outro computador, extraia a pasta completa e selecione **Abrir pasta como cofre** (Open folder as vault).
