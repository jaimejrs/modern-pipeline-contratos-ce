select
    ano_referencia,
    cadastro_ano_disponivel,

    count(*) as total_contratos,

    count(*) filter (
        where situacao_vinculo_orgao = 'sem_cobertura_temporal'
    ) as sem_cobertura_temporal,

    count(*) filter (
        where cadastro_ano_disponivel
            and not gestora_encontrada
    ) as sem_gestora_com_cobertura,

    count(*) filter (
        where cadastro_ano_disponivel
            and not orgao_encontrado
    ) as sem_orgao_com_cobertura,

    count(*) filter (
        where par_gestora_orgao_coerente is false
    ) as pares_divergentes,

    count(*) filter (
        where cod_orgao is null
    ) as cod_orgao_ausente,

    count(*) filter (
        where cod_gestora is null
    ) as cod_gestora_ausente,

    count(*) filter (
        where cod_orgao is not null
            and not regexp_full_match(cod_orgao, '[0-9]{8}')
    ) as cod_orgao_invalido,

    count(*) filter (
        where cod_gestora is not null
            and not regexp_full_match(cod_gestora, '[0-9]{6}')
    ) as cod_gestora_invalido

from {{ ref('contratos_associados') }}

group by
    ano_referencia,
    cadastro_ano_disponivel