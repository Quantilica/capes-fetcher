"""Catálogo CAPES do tema ``bolsistas-uab``: bolsistas da Universidade Aberta do Brasil.

``tier="r1"``: baixa hoje. Cada era do tema é um pacote do CKAN (2013-2016, 2017-2020,
2021-2022, 2023-2025) e traz um CSV por ano-base.
"""

from __future__ import annotations

from ._catalog_base import CapesPackage

GROUP = "bolsistas-uab"
NAME = "Bolsistas da Universidade Aberta do Brasil (UAB)"
# Tema (grupo CKAN) de onde o fetcher descobre os pacotes, uma era por pacote: uma era
# nova que a CAPES publique no tema entra na coleta sem mudar o código.
TEMA = "indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes"
# Recursos que o pacote publica mas cujo conteúdo é de outro conjunto: ``(trecho do
# nome do arquivo, motivo)``. Não entram na coleta, para não misturar dois conjuntos
# no mesmo dataset. O do ProEB é coletado pelo dataset ``bolsistas-proeb`` (veja
# ``catalog.ORIGENS``), e o aviso diz isso.
FORA_DO_CONJUNTO: tuple[tuple[str, str], ...] = (
    (
        "proeb",
        "o CSV do ano-base 2025 do pacote 2023 a 2025 traz bolsistas do ProEB "
        "(mestrados profissionais em rede), não da UAB",
    ),
)

PACKAGES: tuple[CapesPackage, ...] = (
    CapesPackage(
        slug="bolsistas-da-universidade-aberta-do-brasil-uab-2013-a-2016",
        group=GROUP,
        tema="indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes",
        title="Bolsistas da Universidade Aberta do Brasil (UAB)",
        era_start=2013,
        era_end=2016,
        tier="r1",
        n_csv=4,
        n_xlsx=4,
        note="",
    ),
    CapesPackage(
        slug="2017-a-2020-bolsistas-da-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema="indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes",
        title="Bolsistas da Universidade Aberta do Brasil (UAB)",
        era_start=2017,
        era_end=2020,
        tier="r1",
        n_csv=4,
        n_xlsx=4,
        note="",
    ),
    CapesPackage(
        slug="2021-a-2022-bolsistas-da-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema="indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes",
        title="Bolsistas da Universidade Aberta do Brasil (UAB)",
        era_start=2021,
        era_end=2022,
        tier="r1",
        n_csv=2,
        n_xlsx=2,
        note="",
    ),
    CapesPackage(
        slug="2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab",
        group=GROUP,
        tema="indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes",
        title="Bolsistas da Universidade Aberta do Brasil (UAB)",
        era_start=2023,
        era_end=2025,
        tier="r1",
        n_csv=3,
        n_xlsx=3,
        note=(
            "Sumiu do CKAN em 2026-11-28 e voltou em 2026-11-30; CSV por período: "
            "2023-2024, 2024-2025 e 2025-2026."
        ),
    ),
)
