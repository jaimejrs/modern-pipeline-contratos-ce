---
id: "EV-DELTA-05"
tipo: "evidencia"
estado: "rascunho"
criado_em: "2026-12-26"
atualizado_por: "DE - Jaime"
atualizado_em: "2026-12-26"
ultimo_resumo: "Mediu a carga e a repetição do snapshot sobre a Bronze v1 com escrita Delta local."
apoio_ia: "ChatGPT"
resumo: "Carga, escrita local, repetição e conferências levaram 13,968 s. O segundo build preservou as 636.943 versões abertas e os R$ 110.822.959.240,69 elegíveis."
tags:
  - "projeto/conecta-bi"
  - "area/engenharia"
  - "tema/evidencia"
  - "tema/conciliacao"
historias:
  - "[[US-11 - Histórico e camada Gold]]"
responsaveis:
  - "DE - Jaime"
fontes:
  - "Saída agregada de capacidade_historico.py fornecida por Jaime em 26/12/2026."
  - "[[EV-DELTA-04 - Retomada do snapshot dbt na Silver Delta]]"
  - "[[EV-BR-06 - População contratual da Bronze v1]]"
  - "[[EV-BR-09 - Capacidade de leitura e associação da Bronze]]"
  - "[[DEC-DELTA-01 - Persistência Delta e publicação da Gold]]"
  - "[[Matriz de reconciliação]]"
  - "[[product_backlog_building|PBB, Sprint 2, US-11]]"
---

# EV-DELTA-05 - Snapshot e escrita local em escala

## Execução

Em 26/12/2026, Jaime executou `capacidade_historico.py` com o Python principal do serviço `airflow-scheduler`. O script chamou o ambiente dbt em subprocessos. A saída agregada registra `HISTORICO_LOCAL_CONCILIADO`, dbt-core 1.12.8, dbt-duckdb 1.11.1, DuckDB 2.0.1, PyArrow 26.0.1 e deltalake 1.6.6.

SHA-256 da cópia de referência do script avulso — `5aa7731f789f98baaf35401f5d41f851ea02d41b5495cb430a3c4f0ce0e3253a`. A saída não contém horário, commit ou hash do arquivo executado.

## Recorte e método

Leitura da Bronze de contratos v1 no MinIO e escrita em diretório temporário local. A projeção de sete colunas inclui ISN, ano de assinatura, UG, órgão, tipo, valor e grupo de controle. O snapshot usou `isn_sic` como chave e estratégia `check` sobre os demais campos. A classificação da EV-BR-06 restringe a soma elegível. Todas as linhas entraram no ensaio de capacidade, inclusive os registros fora do indicador. Essa escolha não define a política definitiva de quarentena.

O primeiro build criou o histórico no DuckDB. A exportação Parquet alimentou a tabela Delta v0 em lotes de até 32.768 linhas. O leitor conferiu chaves, cardinalidade e igualdade dos campos. O segundo build usou a mesma entrada. A nova exportação foi comparada com a v0, inclusive identificadores SCD e intervalos. O script fez uma única gravação Delta. A repetição exercitou o dbt e a comparação, sem executar um segundo MERGE ou testar uma mudança de negócio real.

| Controle | Esperado | Observado | Diferença |
| --- | ---: | ---: | ---: |
| Linhas históricas | 636.943 | 636.943 | 0 |
| ISNs distintos | 636.943 | 636.943 | 0 |
| Versões abertas | 636.943 | 636.943 | 0 |
| Elegíveis | 199.791 | 199.791 | 0 |
| Valor contratado elegível (R$) | 110.822.959.240,69 | 110.822.959.240,69 | 0,00 |
| Candidato pendente | 1 | 1 | 0 |
| Tipo em revisão | 752 | 752 | 0 |
| Resultado idêntico após a repetição | Sim | Sim | Nenhuma |

## Tempo e recursos

| Etapa | Segundos |
| --- | ---: |
| Projeção da Bronze v1 | 3,542 |
| Primeiro build dbt | 3,938 |
| Exportação | 0,310 |
| Escrita Delta local | 0,306 |
| Releitura e conferência | 0,872 |
| Segundo build dbt | 3,664 |
| Nova exportação | 0,313 |
| Conferência da repetição | 1,011 |
| Total cronometrado | 13,968 |

As cinco primeiras etapas somaram 8,968 s. A repetição e suas verificações somaram 4,988 s. Outros 0,012 s ficaram fora dos blocos individuais. Os tempos dos builds incluem inicialização e testes do projeto reduzido.

A tabela Delta ocupou 26,83 MiB, com um arquivo de dados. A pasta completa ocupou 87,09 MiB ao fim da medição, já incluindo a tabela. O pico de RSS do processo principal foi de 440,39 MiB e o maior pico entre processos filhos foi de 1.072,63 MiB. As medidas não indicam uso simultâneo, pico do contêiner ou pico de disco.

## Conclusão

A execução confirma a repetibilidade do snapshot reduzido sobre o corte real e a integridade da transferência para Delta local. O ensaio de alteração e retomada da EV-DELTA-04 usou dados sintéticos. Permanecem abertos a escrita no MinIO em escala, o histórico incremental do modelo completo, a recuperação do estado persistente e os critérios da Gold na US-11. Revisão humana pendente.

Próxima prova — manter a mesma projeção e controles em um prefixo exclusivo de validação no lake-dev. Medir a escrita, a releitura e a repetição separadamente. Comparar com a referência local sem extrapolar uma execução isolada para o dimensionamento de produção.
