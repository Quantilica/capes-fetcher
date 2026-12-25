"""Catálogo CAPES do tema ``contratos``: contratos administrativos da CAPES.

``tier="r1"``: baixa hoje. Cada era do tema é um pacote do CKAN, com um CSV por período.
"""

from __future__ import annotations

from ._catalog_base import CapesPackage

GROUP = "contratos"
NAME = "Contratos realizados pela CAPES"
# Tema (grupo CKAN) de onde o fetcher descobre os pacotes, uma era por pacote: uma era
# nova que a CAPES publique no tema entra na coleta sem mudar o código.
TEMA = "contratos-realizados-pela-capes"

PACKAGES: tuple[CapesPackage, ...] = (
    CapesPackage(
        slug="dados-relacionados-a-contratos-realizados-pela-capes-2013-a-2016",
        group=GROUP,
        tema="contratos-realizados-pela-capes",
        title="Contratos realizados pela CAPES",
        era_start=2013,
        era_end=2016,
        tier="r1",
        n_csv=1,
        n_xlsx=1,
        note="",
    ),
    CapesPackage(
        slug="2017-a-2020-contratos-realizados-pela-capes",
        group=GROUP,
        tema="contratos-realizados-pela-capes",
        title="Contratos realizados pela CAPES",
        era_start=2017,
        era_end=2020,
        tier="r1",
        n_csv=1,
        n_xlsx=1,
        note="",
    ),
    CapesPackage(
        slug="2021-a-2022-contratos-realizados-pela-capes",
        group=GROUP,
        tema="contratos-realizados-pela-capes",
        title="Contratos realizados pela CAPES",
        era_start=2021,
        era_end=2022,
        tier="r1",
        n_csv=1,
        n_xlsx=1,
        note="",
    ),
    CapesPackage(
        slug="2023-a-2025-contratos-realizados-pela-capes",
        group=GROUP,
        tema="contratos-realizados-pela-capes",
        title="Contratos realizados pela CAPES",
        era_start=2023,
        era_end=2025,
        tier="r1",
        n_csv=2,
        n_xlsx=2,
        note="CSV por período: 2023-2024 e 2025-2026.",
    ),
)
