"""Dataset catalog for capes-fetcher.

Os pacotes do CKAN da CAPES não têm um recurso por ano: cada pacote cobre um
período (ex.: 2021–2024) e publica um CSV por ano dentro dele. O catálogo é
portanto **descoberto** a partir de ``package_show`` — essa é a única forma de
conhecer a URL real do recurso e o ano a que ele se refere.

O catálogo é em duas camadas, com um módulo ``catalog_<dominio>.py`` por grupo
(``CATALOG`` traz os 91 pacotes do CKAN, fatias por era dos 28 temas do portal):

- ``tier="r1"``: baixa hoje (teses, programas, cursos, bolsistas da UAB, contratos e
  licitações); é o que :func:`list_datasets` expande;
- ``tier="listed"``: catalogado, com download em release futura; visível em
  :func:`catalog_rows` e no comando ``catalogo``.

Teses, programas e cursos têm a lista de pacotes em :mod:`capes_fetcher.constants`.
Bolsistas da UAB, contratos e licitações são **descobertos pelo tema**: uma consulta
ao CKAN (``package_search`` no grupo do tema) devolve todas as eras publicadas, e uma
era nova que a CAPES acrescente entra na coleta sem mudar o código nem o ano de
nenhuma constante. O catálogo estático dos três serve ao ``catalogo`` e ao
``discover``.

O catálogo web de teses (``catalogodeteses.capes.gov.br``) só aceita POST com
20 registros por página e não serve para coleta em massa: fica fora.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Iterable
from typing import Any

from quantilica.core.exceptions import CkanError

from . import (
    catalog_bolsas,
    catalog_bolsistas_uab,
    catalog_contratos,
    catalog_cursos,
    catalog_fomento,
    catalog_formacao_professores,
    catalog_gestao,
    catalog_licitacoes,
    catalog_periodicos,
    catalog_pessoas,
    catalog_producao,
    catalog_programas,
    catalog_projetos,
    catalog_teses,
)
from ._catalog_base import CapesPackage
from .client import CapesClient
from .constants import CURSOS_PACKAGES, PROGRAMAS_PACKAGES, TESES_PACKAGES

__all__ = [
    "GROUPS",
    "GROUP_ALIASES",
    "MACRO_ALIASES",
    "CATALOG",
    "TEMAS",
    "FORA_DO_CONJUNTO",
    "CapesPackage",
    "catalog_rows",
    "expand_group",
    "list_datasets",
]

logger = logging.getLogger(__name__)

_MODULES = [
    catalog_teses,
    catalog_programas,
    catalog_cursos,
    catalog_pessoas,
    catalog_producao,
    catalog_projetos,
    catalog_bolsas,
    catalog_formacao_professores,
    catalog_fomento,
    catalog_periodicos,
    catalog_gestao,
    catalog_bolsistas_uab,
    catalog_contratos,
    catalog_licitacoes,
]

# slug do pacote -> descritor, de todos os pacotes catalogados (R1 e listados).
CATALOG: dict[str, CapesPackage] = {
    pkg.slug: pkg for mod in _MODULES for pkg in mod.PACKAGES
}

# Grupos de coleta descoberta pelo tema: grupo (= dataset) -> grupo CKAN do tema.
TEMAS: dict[str, str] = {
    mod.GROUP: mod.TEMA
    for mod in (catalog_bolsistas_uab, catalog_contratos, catalog_licitacoes)
}

# Grupo -> (trecho do nome do arquivo, motivo) dos recursos que o pacote publica e
# que são de outro conjunto de dados; ficam fora da coleta, com aviso.
FORA_DO_CONJUNTO: dict[str, tuple[tuple[str, str], ...]] = {
    catalog_bolsistas_uab.GROUP: catalog_bolsistas_uab.FORA_DO_CONJUNTO,
}

_CACHE: dict[str, list[dict[str, Any]]] = {}

_YEAR_RE = re.compile(r"(19|20)\d{2}")
# Pacotes multianuais (ex.: "...-2013A2016-2020-06-12_2014") trazem o ano do
# recurso depois do último "_"; o primeiro ano do nome é o início da era.
_TRAILING_YEAR_RE = re.compile(r"_((?:19|20)\d{2})$")
_FORMATOS = {"CSV", "ZIP"}


def _slugify(value: str) -> str:
    """Normaliza um nome de recurso para usar como id/partição."""
    normalized = (
        unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    )
    return re.sub(r"[^\w-]+", "-", normalized).strip("-").lower()


def _resource_year(name: str, url: str) -> int | None:
    """Extrai o ano do nome do recurso (fallback: da URL).

    Um sufixo ``_AAAA`` no fim do nome ou do arquivo tem precedência sobre o
    primeiro ano encontrado (que, nos pacotes de várias eras, é o da era).
    """
    stem = url.rsplit("/", 1)[-1].split("?", 1)[0].rsplit(".", 1)[0]
    trailing = _TRAILING_YEAR_RE.search(name) or _TRAILING_YEAR_RE.search(stem)
    if trailing:
        return int(trailing.group(1))
    match = _YEAR_RE.search(name) or _YEAR_RE.search(url.rsplit("/", 1)[-1])
    return int(match.group(0)) if match else None


def _resource_ext(url: str, fmt: str) -> str:
    """Extensão real do arquivo a partir da URL (fallback: formato CKAN)."""
    filename = url.rsplit("/", 1)[-1].split("?", 1)[0]
    if "." in filename:
        return filename.rsplit(".", 1)[-1].lower()
    return fmt.lower()


def _fora_do_conjunto(group: str, url: str) -> str | None:
    """Motivo de o recurso não pertencer ao conjunto do grupo, ou ``None``."""
    filename = url.rsplit("/", 1)[-1].split("?", 1)[0].lower()
    for trecho, motivo in FORA_DO_CONJUNTO.get(group, ()):
        if trecho in filename:
            return motivo
    return None


def _entries_from_packages(
    client: CapesClient,
    group: str,
    base_id: str,
    packages: Iterable[tuple[str, dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Expande pacotes CKAN (``(slug, pacote)``) em uma entrada por recurso CSV/ZIP."""
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for package_slug, package in packages:
        for resource in client.pick_package_resources(package):
            fmt = str(resource.get("format") or "").strip().upper()
            if fmt not in _FORMATOS:
                continue
            url = str(resource.get("url") or "")
            if not url:
                continue
            motivo = _fora_do_conjunto(group, url)
            if motivo:
                logger.warning(
                    "pacote %s: recurso %s fora da coleta de %s: %s",
                    package_slug,
                    url.rsplit("/", 1)[-1],
                    group,
                    motivo,
                )
                continue
            name = str(resource.get("name") or resource.get("id") or package_slug)
            year = _resource_year(name, url)
            ident = f"{base_id}_{year}" if year else f"{base_id}_{_slugify(name)}"
            slug: str | None = None
            if ident in seen:
                # Mantém o sufixo histórico (pacote) e, se ainda colidir,
                # acrescenta o id curto do recurso (estável no CKAN).
                slug = _slugify(package_slug)[:12]
                if f"{ident}_{slug}" in seen:
                    slug = f"{slug}_{_slugify(str(resource.get('id') or name))[:8]}"
                ident = f"{ident}_{slug}"
                n = 1
                while ident in seen:  # último recurso: contador
                    n += 1
                    ident = f"{ident}_{n}"
            seen.add(ident)
            entries.append(
                {
                    "id": ident,
                    "base_id": base_id,
                    "name": name,
                    "url": url,
                    "ext": _resource_ext(url, fmt),
                    "group": group,
                    "year": year,
                    "slug": slug,
                    "remote_size": resource.get("size"),
                    "remote_modified": resource.get("last_modified"),
                }
            )
    return entries


def _entries_for_group(
    group: str, base_id: str, packages: list[str]
) -> list[dict[str, Any]]:
    """Expande uma lista fixa de pacotes (``package_show`` de cada um)."""
    client = CapesClient()
    return _entries_from_packages(
        client,
        group,
        base_id,
        ((slug, client.package_show(slug)) for slug in packages),
    )


def _era_key(package: dict[str, Any]) -> tuple[int, str]:
    """Ordem estável das eras de um tema: pelo primeiro ano do nome, depois o nome."""
    name = str(package.get("name") or "")
    match = _YEAR_RE.search(name)
    return (int(match.group(0)) if match else 9999, name)


def _entries_for_tema(group: str, tema: str) -> list[dict[str, Any]]:
    """Expande todas as eras publicadas de um tema (uma consulta ao CKAN).

    Raises:
        CkanError: O tema não devolveu nenhum pacote (portal fora do ar ou tema
            renomeado): vira erro, nunca uma coleta vazia.
    """
    client = CapesClient()
    found = sorted(client.packages_of_tema(tema), key=_era_key)
    if not found:
        raise CkanError(f"o tema {tema!r} não devolveu nenhum pacote no CKAN da CAPES")
    names = {str(p.get("name")) for p in found}
    for slug in sorted(pkg for pkg in CATALOG if CATALOG[pkg].group == group):
        if slug not in names:
            logger.warning(
                "pacote %s do catálogo não está mais no tema %s do CKAN; o que já "
                "foi baixado fica no bruto",
                slug,
                tema,
            )
    return _entries_from_packages(
        client, group, group, ((str(p.get("name")), p) for p in found)
    )


def _group_entries(group: str) -> list[dict[str, Any]]:
    """Entries do grupo, com cache por processo."""
    if group in _CACHE:
        return _CACHE[group]
    if group == "teses":
        entries = _entries_for_group("teses", "teses", TESES_PACKAGES)
    elif group == "programas":
        entries = _entries_for_group("programas", "programas", PROGRAMAS_PACKAGES)
    elif group == "cursos":
        entries = _entries_for_group("cursos", "cursos", CURSOS_PACKAGES)
    elif group in TEMAS:
        entries = _entries_for_tema(group, TEMAS[group])
    elif group in GROUPS:
        entries = []  # só pacotes listados (download em release futura)
    else:
        raise ValueError(f"Grupo desconhecido: {group!r}")
    _CACHE[group] = entries
    return entries


GROUPS: dict[str, dict[str, Any]] = {
    mod.GROUP: {"name": mod.NAME, "entries": []} for mod in _MODULES
}

# Macro-aliases: um apelido que engloba vários grupos canônicos.
MACRO_ALIASES: dict[str, list[str]] = {
    "pos-graduacao": [
        "teses",
        "programas",
        "cursos",
        "pessoas",
        "producao",
        "projetos",
    ],
    "bolsas-e-fomento": [
        "bolsas",
        "formacao-professores",
        "fomento",
        "bolsistas-uab",
    ],
    "institucional": ["periodicos", "gestao", "contratos", "licitacoes"],
}

GROUP_ALIASES: dict[str, list[str]] = {
    **MACRO_ALIASES,
    "padrao": ["teses"],
    "principal": ["teses"],
    "teses_dissertacoes": ["teses"],
    "teses-dissertacoes": ["teses"],
    "pos_graduacao": ["programas"],
    "docentes": ["pessoas"],
    "discentes": ["pessoas"],
    "producao-intelectual": ["producao"],
    "capes": ["gestao"],
}


def expand_group(key: str) -> list[str]:
    """Expande um grupo, alias ou macro-alias em ids canônicos de grupo.

    Raises:
        ValueError: Se ``key`` não for grupo nem alias.
    """
    if key in GROUPS:
        return [key]
    targets = GROUP_ALIASES.get(key)
    if targets is None:
        raise ValueError(f"Grupo desconhecido: {key!r}")
    return [t for t in targets if t in GROUPS]


def list_datasets(group: str | None = None) -> list[dict[str, Any]]:
    """Lista recursos reais dos pacotes CKAN R1.

    Teses, programas e cursos vêm da lista fixa de pacotes; bolsistas da UAB,
    contratos e licitações, de todas as eras do tema no CKAN. Só o tier ``r1``
    baixa hoje; os demais pacotes aparecem em :func:`catalog_rows`.
    """
    groups = list(GROUPS) if group is None else expand_group(group)
    entries: list[dict[str, Any]] = []
    for group_id in groups:
        entries.extend(_group_entries(group_id))
    return entries


def catalog_rows(
    group: str | None = None, tier: str | None = None
) -> list[dict[str, Any]]:
    """Linhas do catálogo estático (um pacote por linha), sem rede."""
    groups = set(GROUPS if group is None else expand_group(group))
    return [
        pkg.to_dict()
        for pkg in CATALOG.values()
        if pkg.group in groups and (tier is None or pkg.tier == tier)
    ]
