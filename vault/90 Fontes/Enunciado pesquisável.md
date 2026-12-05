---
id: "F01T"
tipo: "transcricao"
estado: "documentado"
resumo: "Transcrição pesquisável do caso da mentoria, com página e link direto para o PDF."
tags:
  - "projeto/conecta-bi"
  - "area/gestao"
  - "tema/fontes"
fontes:
  - "[[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf]]"
aliases:
  - "Caso em texto"
  - "Enunciado da mentoria"
---

# Enunciado pesquisável

Texto extraído das quatro páginas para pesquisa e uso por leitores de Markdown. A paginação acompanha o original. Para a disposição visual de quadros e tabelas, abra o link da página correspondente. A grafia dos arquivos originais foi preservada.

## Página 1

Abrir a página no original · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=1|Caso, p. 1]]

> PROJETO 01  •  CASO DE NEGÓCIO COLABORATIVO  
> Inteligência sobre  
> Contratos Públicos  
> API do Ceará Transparente • Amazon S3 • Stage • Data Warehouse • Power BI  
> 1 Contexto e desafio  
> Neste caso de negócio simulado, uma equipe de gestão pública precisa acompanhar os contratos do  
> Estado do Ceará e compreender como os valores contratados estão distribuídos entre órgãos e  
> fornecedores. Os dados precisam ser integrados e organizados para apoiar análises confiáveis.  
> A equipe deverá consumir a API de contratos do Ceará Transparente, complementar os códigos dos  
> órgãos com as descrições disponíveis em arquivos no Amazon S3 e construir uma solução completa, da  
> ingestão dos dados ao painel no Power BI.  
> 2 Objetivo e fontes de dados  
> Entregar um pipeline executável, uma stage organizada, um Data Warehouse dimensional e um painel  
> validado. Cada mentorado escolherá um papel e realizará sua parte em colaboração com os demais  
> integrantes.  
> Fonte Utilização no projeto  
> API de contratos Origem dos registros de contratos. Explorar campos, identificadores, datas, paginação  
> e filtros disponíveis.  
> Bucket no Amazon S3 Arquivos com códigos e descrições dos órgãos para complementar os contratos. As  
> credenciais serão fornecidas aos integrantes do projeto.  
> Antes da implementação, registrar o endpoint da API, o bucket e o caminho dos arquivos, o período  
> analisado e a frequência de atualização acordados com o mentor. As credenciais não devem constar da  
> documentação ou do repositório.  

## Página 2

Abrir a página no original · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=2|Caso, p. 2]]

> 3 Papéis e responsabilidades  
> Cada participante deverá registrar seu papel e suas tarefas. As decisões sobre campos, regras de  
> negócio e critérios de validação deverão ser compartilhadas com toda a equipe.  
> Engenheiro de Dados  
> • Consumir a API e os arquivos do S3, tratando paginação, falhas de acesso e tentativas de  
> reexecução.  
> • Implementar as estruturas de stage definidas pelo Analista de Dados e automatizar as cargas da  
> stage e do DW.  
> • Registrar data e identificação da carga, origem, quantidade de registros processados e erros.  
> Entregas: código de extração e carga, pipeline executável, stage e DW populados, logs e instruções de  
> configuração.  
> Analista de Dados  
> • Modelar a stage e o DW, definindo granularidade, fatos, dimensões, chaves, tipos de dados e  
> relacionamentos.  
> • Definir a associação dos códigos da API com o cadastro de órgãos do S3 e as regras de  
> transformação e qualidade.  
> • Validar a integridade, as contagens e os totais, em conjunto com Engenharia e BI.  
> Entregas: modelos de dados, scripts SQL de criação das estruturas, dicionário de dados, mapeamento  
> origem e destino e consultas de validação.  
> Analista de BI  
> • Traduzir as perguntas de negócio em indicadores e construir o modelo semântico do Power BI a partir  
> do DW.  
> • Criar medidas DAX, filtros e visualizações com definições claras de datas e valores.  
> • Conferir os indicadores com o Analista de Dados e apresentar as conclusões e limitações da análise.  
> Entregas: arquivo PBIX, catálogo de indicadores e painel com análises dos resultados.  
> 4 Organização do trabalho  
> O trabalho começa em conjunto: Engenharia explora o acesso às fontes, o Analista de Dados propõe os  
> modelos e o Analista de BI define os indicadores. A equipe deverá manter tarefas com responsáveis,  
> dependências e status, além de registrar decisões e impedimentos.  
> O cronograma e as ferramentas de ingestão e armazenamento serão acordados com o mentor. Power BI  
> é a ferramenta definida para o painel. Ciência de Dados poderá ser incorporada em uma etapa futura,  
> com escopo próprio.  

## Página 3

Abrir a página no original · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=3|Caso, p. 3]]

> 5 Etapas de execução  
> Etapa Atividade e resultado esperado  
> 1 Exploração Inspecionar as duas fontes e documentar campos, códigos, formato dos arquivos e  
> limitações. Definir o período de análise.  
> 2 Modelagem Desenhar a stage e o DW. Documentar o significado de cada linha da fato, as chaves e as  
> regras de integração e atualização.  
> 3 Ingestão e stage Extrair os contratos e os órgãos em estruturas separadas. Preservar os identificadores e  
> registrar os metadados de carga.  
> 4 Integração e DW Associar os órgãos por código, aplicar as regras acordadas e carregar dimensões e fatos.  
> Validar contagens, chaves e valores.  
> 5 Power BI Construir o modelo semântico e as medidas. Criar o painel e reconciliar os resultados com  
> consultas no DW.  
> 6 Apresentação Executar o fluxo completo, demonstrar o painel e apresentar decisões, evidências de  
> validação e contribuições individuais.  
> 6 Requisitos de qualidade e carga  
> • Preservar zeros à esquerda nos códigos de órgãos e padronizar os identificadores de forma  
> documentada antes da associação.  
> • Verificar códigos duplicados no cadastro do S3. A integração não poderá multiplicar contratos ou  
> valores.  
> • Manter os contratos sem correspondência no cadastro de órgãos, usando identificação de órgão não  
> encontrado e registrando a ocorrência.  
> • Garantir que a reexecução de uma carga não duplique contratos nem infle os indicadores.  
> Demonstrar essa validação com evidências.  
> • Definir como tratar alterações em contratos existentes e como preservar ou atualizar seu histórico,  
> sem somar versões como contratos distintos.  
> • Validar tipos, datas, valores, nulos críticos e integridade das chaves. Documentar exclusões ou  
> rejeições e seus motivos.  
> • Conferir contagens e totais entre stage, DW e Power BI para o mesmo recorte e a mesma  
> granularidade.  
> • Manter credenciais fora do código e do controle de versão. Fornecer apenas um exemplo de  
> configuração sem segredos.  

## Página 4

Abrir a página no original · [[Projeto-01---Inteligncia-sobre-Contratos-Publicos.pdf#page=4|Caso, p. 4]]

> 7 Perguntas de negócio do painel  
> • Qual é o valor total contratado no período analisado?  
> • Quais órgãos concentram os maiores valores contratados?  
> • Quais fornecedores possuem mais contratos e maiores valores?  
> • Como as contratações evoluem ao longo do tempo?  
> • Quais contratos estão próximos do fim da vigência?  
> • Quantos contratos estão sem correspondência no cadastro de órgãos?  
> A equipe deverá confirmar a viabilidade de cada indicador após explorar a API. Para a análise temporal,  
> documentar qual data será usada. Para vencimentos, definir a data de referência e a janela de  
> proximidade. Valor contratado não representa valor efetivamente pago; pagamentos só poderão ser  
> apresentados se houver dados que sustentem esse indicador.  
> 8 Entrega final  
> • Repositório ou pasta organizada com os códigos, dependências, scripts SQL e configuração de  
> exemplo sem credenciais.  
> • Modelos da stage e do DW, dicionário de dados e regras de integração, transformação e atualização.  
> • Pipeline executável e evidências das cargas, incluindo reexecução e tratamento de registros sem  
> órgão identificado.  
> • Arquivo PBIX, catálogo dos indicadores e evidências de conciliação com o DW.  
> • README com instruções para configurar e executar a solução, limitações conhecidas e identificação  
> da contribuição de cada integrante.  
> 9 Critérios de avaliação  
> Critério Evidência esperada  
> Integração e execução As duas fontes alimentam o fluxo; a carga é rastreável e pode ser reexecutada.  
> Modelagem e qualidade Granularidade clara, relações consistentes e ausência de duplicações  
> indevidas.  
> Indicadores e painel Medidas corretas, filtros coerentes e respostas às perguntas de negócio.  
> Documentação e colaboração Outro integrante consegue executar a solução; responsabilidades e decisões  
> estão registradas.  
> Na apresentação, cada mentorado deverá explicar o que construiu, como validou sua entrega e como ela  
> se conecta ao trabalho dos colegas. A avaliação considera o resultado coletivo e a contribuição  
> individual.
