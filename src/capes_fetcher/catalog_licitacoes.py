"""Catálogo CAPES do tema ``licitacoes``: licitações e contratações da CAPES.

``tier="r1"``: baixa hoje. O tema tem uma só era publicada (2023-2025).
"""

from __future__ import annotations

from ._catalog_base import CapesPackage

GROUP = "licitacoes"
NAME = "Licitações da CAPES"
# Tema (grupo CKAN) de onde o fetcher descobre os pacotes, uma era por pacote: uma era
# nova que a CAPES publique no tema entra na coleta sem mudar o código.
TEMA = "licitacoes-da-capes"

PACKAGES: tuple[CapesPackage, ...] = (
    CapesPackage(
        slug="2023-a-2025-licitacoes-da-capes",
        group=GROUP,
        tema="licitacoes-da-capes",
        title="Licitações da CAPES",
        era_start=2023,
        era_end=2025,
        tier="r1",
        n_csv=2,
        n_xlsx=2,
        note=(
            "Tema novo (única era publicada até 2026-12-25); CSV por período: "
            "2023-2024 e 2025-2026."
        ),
    ),
)
