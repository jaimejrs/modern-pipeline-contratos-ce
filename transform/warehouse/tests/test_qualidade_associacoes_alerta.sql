{{ config(severity='warn') }}

select *
from {{ ref('qualidade_associacoes_ano') }}

where sem_orgao_com_cobertura > 0
   or sem_gestora_com_cobertura > 0
   or pares_divergentes > 0
   or cod_orgao_ausente > 0
   or cod_gestora_ausente > 0
   or cod_orgao_invalido > 0
   or cod_gestora_invalido > 0