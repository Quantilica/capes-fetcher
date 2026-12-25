"""Dataset catalog for capes-fetcher.

Os pacotes do CKAN da CAPES não têm um recurso por ano: cada pacote cobre um
período (ex.: 2021–2024) e publica um CSV por ano dentro dele. O catálogo é
portanto **descoberto** a partir de ``package_show`` — essa é a única forma de
conhecer a URL real do recurso e o ano a que ele se refere.

O catálogo é em duas camadas, com um módulo ``catalog_<dominio>.py`` por grupo
(``CATALOG`` traz os 91 pacotes do CKAN, fatias por era dos 28 temas do portal):

- ``tier="r1"``: baixa hoje (teses, programas, cursos, bolsistas da UAB e do ProEB,
  ofertas da UAB, contratos e licitações); é o que :func:`list_datasets` expande;
- ``tier="listed"``: catalogado, com download em release futura; visível em
  :func:`catalog_rows` e no comando ``catalogo``.

Teses, programas e cursos têm a lista de pacotes em :mod:`capes_fetcher.constants`.
Bolsistas da UAB, ofertas da UAB, contratos e licitações são **descobertos pelo tema**:
uma consulta ao CKAN (``package_search`` no grupo do tema) devolve todas as eras
publicadas, e uma era nova que a CAPES acrescente entra na coleta sem mudar o código
nem o ano de nenhuma constante. O catálogo estático deles serve ao ``catalogo`` e ao
``discover``.

O ProEB (``bolsistas-proeb``) não tem tema nem pacote próprio na fonte: o arquivo do
ano-base 2025 é publicado dentro do pacote de bolsistas da UAB 2023 a 2025. O catálogo
declara essa origem (``ORIGENS``: pacote e trecho do nome do arquivo); se o arquivo
sumir do pacote, a listagem falha com a causa (que o plugin isola do resto da coleta)
e o ``discover`` acusa a origem ausente.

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
    catalog_bolsistas_proeb,
    catalog_bolsistas_uab,
    catalog_contratos,
    catalog_cursos,
    catalog_fomento,
    catalog_formacao_professores,
    catalog_gestao,
    catalog_licitacoes,
    catalog_ofertas_uab,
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
    "ORIGENS",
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
    catalog_bolsistas_proeb,
    catalog_ofertas_uab,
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
    for mod in (
        catalog_bolsistas_uab,
        catalog_ofertas_uab,
        catalog_contratos,
        catalog_licitacoes,
    )
}

# Grupos de coleta apontada para um recurso: grupo (= dataset) -> (pacote do CKAN,
# trecho do nome do arquivo). O recurso mora no pacote de outro tema, então o catálogo
# o declara em vez de descobri-lo; sem o recurso no pacote, a listagem do grupo falha
# com a causa.
ORIGENS: dict[str, tuple[str, str]] = {
    catalog_bolsistas_proeb.GROUP: (
        catalog_bolsistas_proeb.ORIGEM_PACOTE,
        catalog_bolsistas_proeb.ORIGEM_ARQUIVO,
    ),
}

# Grupo -> (trecho do nome do arquivo, motivo) dos recursos que o pacote publica e
# que são de outro conjunto de dados; ficam fora da coleta, com aviso.
FORA_DO_CONJUNTO: dict[str, tuple[tuple[str, str], ...]] = {
    catalog_bolsistas_uab.GROUP: catalog_bolsistas_uab.FORA_DO_CONJUNTO,
}

_CACHE: dict[str, list[dict[str, Any]]] = {}
# Pacotes que o ``package_search`` de um tema já trouxe, por nome: a coleta apontada
# para um recurso (``ORIGENS``) reaproveita o pacote hospedeiro, sem pedi-lo de novo.
_PACOTES: dict[str, dict[str, Any]] = {}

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


def _nome_do_arquivo(url: str) -> str:
    """Nome do arquivo da URL, em minúsculas e sem a consulta."""
    return url.rsplit("/", 1)[-1].split("?", 1)[0].lower()


def _fora_do_conjunto(group: str, url: str) -> str | None:
    """Motivo de o recurso não pertencer ao conjunto do grupo, ou ``None``."""
    filename = _nome_do_arquivo(url)
    for trecho, motivo in FORA_DO_CONJUNTO.get(group, ()):
        if trecho in filename:
            return motivo
    return None


def _coletado_em(package_slug: str, url: str) -> str | None:
    """Grupo que coleta o recurso por ``ORIGENS`` (é de outro conjunto, não perdido)."""
    filename = _nome_do_arquivo(url)
    for group, (pacote, trecho) in ORIGENS.items():
        if package_slug == pacote and trecho in filename:
            return group
    return None


def _recursos_do_grupo(
    group: str,
    package_slug: str,
    package: dict[str, Any],
    *,
    so_arquivos_com: str | None,
) -> dict[str, Any]:
    """O pacote só com os recursos que pertencem ao conjunto do grupo.

    Tira os recursos de outro conjunto (``FORA_DO_CONJUNTO``, com aviso) e, na coleta
    apontada para um recurso, os que não têm ``so_arquivos_com`` no nome do arquivo.
    """
    mantidos: list[dict[str, Any]] = []
    for resource in package.get("resources") or []:
        url = str(resource.get("url") or "")
        if so_arquivos_com and so_arquivos_com not in _nome_do_arquivo(url):
            continue
        motivo = _fora_do_conjunto(group, url) if url else None
        if motivo:
            fmt = str(resource.get("format") or "").strip().upper()
            if fmt in _FORMATOS:
                destino = _coletado_em(package_slug, url)
                logger.log(
                    logging.INFO if destino else logging.WARNING,
                    "pacote %s: recurso %s fora da coleta de %s: %s%s",
                    package_slug,
                    url.rsplit("/", 1)[-1],
                    group,
                    motivo,
                    f" (coletado em {destino})" if destino else "",
                )
            continue
        mantidos.append(resource)
    return {**package, "resources": mantidos}


def _entries_from_packages(
    client: CapesClient,
    group: str,
    base_id: str,
    packages: Iterable[tuple[str, dict[str, Any]]],
    *,
    so_arquivos_com: str | None = None,
) -> list[dict[str, Any]]:
    """Expande pacotes CKAN (``(slug, pacote)``) em uma entrada por recurso CSV/ZIP.

    ``so_arquivos_com`` fica só com os recursos cujo nome de arquivo tem o trecho (a
    coleta apontada para um recurso de um pacote de outro tema).
    """
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for package_slug, package in packages:
        # O filtro por arquivo vem ANTES de o core agrupar os recursos pelo ``name``: se
        # a fonte publicar dois arquivos de conjuntos diferentes com o mesmo nome, o
        # agrupamento descartaria um deles.
        do_grupo = _recursos_do_grupo(
            group, package_slug, package, so_arquivos_com=so_arquivos_com
        )
        for resource in client.pick_package_resources(do_grupo):
            fmt = str(resource.get("format") or "").strip().upper()
            if fmt not in _FORMATOS:
                continue
            url = str(resource.get("url") or "")
            if not url:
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
    _PACOTES.update({str(p.get("name")): p for p in found})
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


def _entries_for_origem(group: str, pacote: str, trecho: str) -> list[dict[str, Any]]:
    """Expande o recurso que o catálogo aponta num pacote de outro tema.

    Raises:
        CkanError: O pacote não existe mais ou não traz nenhum CSV/ZIP com o trecho no
            nome do arquivo (a CAPES moveu, renomeou ou corrigiu o arquivo): vira erro,
            nunca uma coleta vazia.
    """
    client = CapesClient()
    # O pacote hospedeiro já vem no ``package_search`` do tema dele, quando esse tema
    # foi listado nesta execução: uma consulta a menos numa fonte lenta.
    hospedeiro = _PACOTES.get(pacote)
    if hospedeiro is None:
        hospedeiro = client.package_show(pacote)
    entries = _entries_from_packages(
        client, group, group, [(pacote, hospedeiro)], so_arquivos_com=trecho
    )
    if not entries:
        raise CkanError(
            f"o pacote {pacote!r} não traz mais um CSV com {trecho!r} no nome do "
            f"arquivo; a origem de {group} mudou na fonte (confira o ``discover``)"
        )
    return entries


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
    elif group in ORIGENS:
        entries = _entries_for_origem(group, *ORIGENS[group])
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
        "bolsistas-proeb",
        "ofertas-uab",
    ],
    "uab": ["bolsistas-uab", "ofertas-uab"],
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


def list_datasets(
    group: str | None = None, *, falhas: dict[str, str] | None = None
) -> list[dict[str, Any]]:
    """Lista recursos reais dos pacotes CKAN R1.

    Teses, programas e cursos vêm da lista fixa de pacotes; bolsistas da UAB, ofertas
    da UAB, contratos e licitações, de todas as eras do tema no CKAN; o ProEB, do
    recurso que o catálogo aponta. Só o tier ``r1`` baixa hoje; os demais pacotes
    aparecem em :func:`catalog_rows`.

    Args:
        group: Grupo, alias ou macro-alias; ``None`` lista todos os grupos.
        falhas: Se dado, a falha de um grupo descoberto pelo tema (``TEMAS``) ou
            apontado para um recurso (``ORIGENS``) não interrompe a listagem dos
            outros: o grupo fica sem entradas e a causa entra aqui (grupo -> causa),
            além do erro no log. Sem ele, a falha sobe como exceção. Os grupos de
            lista fixa (teses, programas e cursos) sempre falham alto.

    Raises:
        CkanError: Um grupo não listou (portal fora do ar, tema vazio, arquivo de
            origem sumido) e ``falhas`` não foi dado.
    """
    groups = list(GROUPS) if group is None else expand_group(group)
    entries: list[dict[str, Any]] = []
    for group_id in groups:
        try:
            found = _group_entries(group_id)
        except Exception as exc:  # noqa: BLE001 - isolada por grupo, com a causa
            if falhas is None or group_id not in (*TEMAS, *ORIGENS):
                raise
            causa = f"{type(exc).__name__}: {exc}"
            logger.error(
                "grupo %s não pôde ser listado (%s); os outros grupos seguem",
                group_id,
                causa,
            )
            falhas[group_id] = causa
            continue
        entries.extend(found)
    return entries


def catalog_rows(
    group: str | None = None, tier: str | None = None
) -> list[dict[str, Any]]:
    """Linhas do catálogo estático (um pacote por linha), sem rede."""
    groups = set(GROUPS if group is None else expand_group(group))
    rows = [
        pkg.to_dict()
        for pkg in CATALOG.values()
        if pkg.group in groups and (tier is None or pkg.tier == tier)
    ]
    if tier in (None, "r1"):
        rows += [_row_of_origem(g) for g in ORIGENS if g in groups]
    return rows


def _row_of_origem(group: str) -> dict[str, Any]:
    """Linha do catálogo de um grupo apontado para um recurso (``ORIGENS``).

    O pacote é o que hospeda o arquivo, de outro tema; ``n_csv`` conta só o recurso
    coletado.
    """
    pacote, _ = ORIGENS[group]
    hospedeiro = CATALOG[pacote]
    return CapesPackage(
        slug=pacote,
        group=group,
        tema=hospedeiro.tema,
        title=str(GROUPS[group]["name"]),
        era_start=2025,
        era_end=2025,
        tier="r1",
        n_csv=1,
        n_xlsx=0,
        note=catalog_bolsistas_proeb.ORIGEM_NOTA,
    ).to_dict()
