-- Execute no DuckDB configurado por DBT_DUCKDB_PATH (somente leitura).
-- Consultas agregadas [resumos], sem documentos ou nomes de pessoas.

-- 1. Entrada: cada ISN deve aparecer uma vez.
select count(*) as linhas, count(distinct isn_sic) as instrumentos,
       sum(valor_contrato) as valor_instrumentos
from main_silver.stg_contratos;

-- 2. Qualidade: deve retornar zero linhas para permitir o historico.
select motivo_rejeicao, count(*) as quantidade
from main_silver.contratos_rejeitados
group by motivo_rejeicao;

-- 3. Historico completo versus posicao corrente.
select count(*) as total_versoes,
       count(*) filter (where dbt_valid_to is null) as versoes_correntes,
       count(*) filter (where dbt_valid_to is not null) as versoes_encerradas
from main_silver_historico.snap_contratos;

-- 4. Total corrente de todos os instrumentos. Nao somar todas as versoes.
select count(*) as instrumentos, sum(valor_contrato) as valor_instrumentos
from main_silver.contratos_correntes;

-- 5. Tipos antes de aplicar a populacao [quais instrumentos entram na analise].
select descricao_tipo, count(*) as quantidade, sum(valor_contrato) as valor
from main_silver.contratos_correntes
group by descricao_tipo
order by descricao_tipo;

-- 6. Cadastro: deve retornar zero linhas.
select ano, codigo, count(*) as quantidade
from main_silver.unidades_gestoras_ano
group by ano, codigo
having count(*) > 1;

-- 7. Datas sentinela: verificar o lote mais recente no staging [entrada tratada].
-- Alertas podem existir sem rejeicao; nenhum ano 0001 deve restar.
select count(*) filter (where alerta_data_sentinela) as instrumentos_com_alerta,
       count(*) filter (where year(data_assinatura) = 1
                        or year(data_inicio) = 1
                        or year(data_termino) = 1
                        or year(data_termino_original) = 1
                        or year(data_rescisao) = 1) as datas_0001_restantes,
       count(*) filter (where motivo_rejeicao is not null) as instrumentos_rejeitados
from main_silver.stg_contratos;


-- 8. Populacao analitica do piloto: preservar os orfaos nos totais.
select count(*) as linhas,
       count(distinct isn_sic) as instrumentos,
       sum(valor_contrato) as valor_total,
       count(*) filter (where not orgao_encontrado) as orfaos,
       sum(valor_contrato) filter (where not orgao_encontrado) as valor_orfaos
from main_silver.contratos_associados
where descricao_tipo in ('CONTRATO', 'CONTRATO DE RATEIO', 'CONTRATO.SUBVENCAO');
