"""Catálogo CAPES do tema ``ofertas-uab``: ofertas de cursos do Programa UAB, por polo.

``tier="r1"``: baixa hoje. Cada era do tema é um pacote do CKAN (2013-2016, 2017-2020,
2021-2022, 2023-2025) e traz um CSV por ano de início da oferta. É o tema "Programa
Universidade Aberta do Brasil (UAB)", que não se confunde com o de bolsistas da UAB.
"""

from __future__ import annotations

from ._catalog_base import CapesPackage

GROUP = "ofertas-uab"
NAME = "Ofertas de cursos do Programa Universidade Aberta do Brasil (UAB)"
# Tema (grupo CKAN) de onde o fetcher descobre os pacotes, uma era por pacote: uma era
# nova que a CAPES publique no tema entra na coleta sem mudar o código.
TEMA = "programa-universidade-aberta-do-brasil-uab"

PACKAGES: tuple[CapesPackage, ...] = (
    CapesPackage(
        slug="programa-universidade-aberta-do-brasil-uab-2013-a-2016",
        group=GROUP,
        tema=TEMA,
        title="Programa Universidade Aberta do Brasil (UAB)",
        era_start=2013,
        era_end=2016,
        tier="r1",
        n_csv=4,
        n_xlsx=4,
        note="",
    ),
    CapesPackage(
        slug="2017-a-2020-programa-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema=TEMA,
        title="Programa Universidade Aberta do Brasil (UAB)",
        era_start=2017,
        era_end=2020,
        tier="r1",
        n_csv=4,
        n_xlsx=4,
        note="",
    ),
    CapesPackage(
        slug="2021-a-2022-programa-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema=TEMA,
        title="Programa Universidade Aberta do Brasil (UAB)",
        era_start=2021,
        era_end=2022,
        tier="r1",
        n_csv=2,
        n_xlsx=2,
        note="",
    ),
    CapesPackage(
        slug="2023-a-2025-programa-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema=TEMA,
        title="Programa Universidade Aberta do Brasil (UAB)",
        era_start=2023,
        era_end=2025,
        tier="r1",
        n_csv=3,
        n_xlsx=3,
        note=(
            "Ganhou um terceiro CSV (e XLSX) até 2026-11-28; CSV por ano de início "
            "da oferta: 2023, 2024 e 2025."
        ),
    ),
)
