"""Executa entrada, qualidade, SCD2 e visao corrente, nessa ordem."""

import os
from pathlib import Path

from dbt.cli.main import dbtRunner

PROJECT = Path(__file__).resolve().parents[1]


def main():
    for variable in ("DBT_CONTRATOS_CSV", "DBT_GESTORAS_CSV"):
        value = os.environ.get(variable)
        if not value or not Path(value).is_file():
            raise SystemExit(f"Informe {variable} com o caminho de um CSV existente.")
        os.environ[variable] = Path(value).resolve().as_posix()

    os.chdir(PROJECT)
    # Uma falha encerra o fluxo antes de avancar ao historico ou ao consumo.
    steps = [
        ["build", "--select", "path:models/silver"],
        ["snapshot", "--select", "snap_contratos"],
        ["test", "--select", "snap_contratos"],
        ["build", "--select", "path:models/consumo"],
    ]
    for step in steps:
        result = dbtRunner().invoke([*step, "--profiles-dir", "."])
        if not result.success:
            raise SystemExit(1)
    print("Silver piloto concluida. Consulte main_silver.contratos_correntes.")


if __name__ == "__main__":
    main()
