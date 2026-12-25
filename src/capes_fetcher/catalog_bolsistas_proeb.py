"""Catálogo CAPES do dataset ``bolsistas-proeb``: bolsistas do ProEB, ano-base 2025.

``tier="r1"``: baixa hoje. Diferente dos outros conjuntos, este não tem um tema (grupo
CKAN) nem um pacote próprio: a CAPES publicou o arquivo dentro do pacote de bolsistas da
Universidade Aberta do Brasil (UAB) 2023 a 2025, e o catálogo aponta para ele
explicitamente (pacote e trecho do nome do arquivo). Os pacotes do tema próprio do ProEB
(2013 a 2022) ficam listados no grupo ``bolsas``, sem download.
"""

from __future__ import annotations

from ._catalog_base import CapesPackage

GROUP = "bolsistas-proeb"
NAME = "Bolsistas do ProEB (mestrados profissionais em rede nacional)"
# Onde o arquivo mora: pacote do CKAN e trecho do nome do arquivo que o identifica. O
# pacote é de outro tema (bolsistas da UAB); se a CAPES mover ou renomear o arquivo, a
# listagem do grupo falha com esta explicação e o ``discover`` acusa a origem ausente.
ORIGEM_PACOTE = "2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab"
ORIGEM_ARQUIVO = "proeb"
ORIGEM_NOTA = (
    "Ano-base 2025 do ProEB, publicado pela fonte dentro do pacote de bolsistas da UAB "
    "2023 a 2025 (arquivo br-capes-bolsas-proeb-2025-2026-10-01.csv); o pacote não é "
    "do ProEB."
)

# Nenhum pacote próprio: o único pacote que traz o arquivo é o de bolsistas-uab.
PACKAGES: tuple[CapesPackage, ...] = ()
