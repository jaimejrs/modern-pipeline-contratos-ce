{% macro verificar_bronze(versao_contratos, versao_unidades) %}
    {% if not modules.re.fullmatch('[0-9]{1,16}', versao_contratos | string)
          or not modules.re.fullmatch('[0-9]{1,16}', versao_unidades | string) %}
        {{ exceptions.raise_compiler_error('Informe versões Delta inteiras e não negativas.') }}
    {% endif %}

    {% set contratos %}
        select
            count(*) as linhas,
            count(distinct id) as chaves,
            max(epoch_us(_observed_at)) as ultima_observacao_us
        from delta_scan('s3://lake-dev/bronze/contratos', version => {{ versao_contratos | int }})
    {% endset %}
    {% set unidades %}
        select
            count(*) as linhas,
            count(distinct (ano, codigo)) as chaves,
            count(*) filter (where starts_with(codigo, '0')) as codigos_com_zero_inicial,
            count(*) filter (where ano is null or codigo is null) as chaves_nulas
        from delta_scan('s3://lake-dev/bronze/unidades', version => {{ versao_unidades | int }})
    {% endset %}

    {% if execute %}
        {% set c = run_query(contratos).rows[0] %}
        {% set u = run_query(unidades).rows[0] %}
        {% if not c[0] or not u[0] or c[0] != c[1] or u[0] != u[1] or u[3] or c[2] is none %}
            {{ exceptions.raise_compiler_error('Leitura Bronze vazia ou com chaves duplicadas/nulas.') }}
        {% endif %}
        {{ log('BRONZE contratos versao=' ~ (versao_contratos | int) ~ ' linhas=' ~ c[0]
               ~ ' chaves=' ~ c[1] ~ ' ultima_observacao_us=' ~ c[2], info=true) }}
        {{ log('BRONZE unidades versao=' ~ (versao_unidades | int) ~ ' linhas=' ~ u[0]
               ~ ' chaves=' ~ u[1] ~ ' codigos_com_zero_inicial=' ~ u[2], info=true) }}
    {% endif %}
{% endmacro %}
