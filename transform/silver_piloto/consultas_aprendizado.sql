-- Execute no DuckDB conectado ao arquivo silver_piloto_v2.duckdb.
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
