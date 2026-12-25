"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import email.utils
import json
import logging
import os
from dataclasses import replace
from pathlib import Path
from typing import Any

import typer
from quantilica.cli.sdk import (
    CheckPlan,
    CheckPlanItem,
    FetcherApp,
    default_client,
    make_resolve_groups,
)
from quantilica.cli.ui import get_console
from quantilica.core.http import HttpClient, HttpStatusError
from quantilica.core.manifests import manifest_sidecar_path
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from .catalog import GROUP_ALIASES, GROUPS, catalog_rows
from .catalog import list_datasets as _list_datasets
from .constants import CAPES_CKAN_URL
from .network import apply_address_family
from .storage import DataRepository

try:
    from quantilica.cli.sdk import EXIT_SYNC_PARTIAL, LISTING_ERROR_REASON
except ImportError:  # quantilica-cli anterior à 0.30.1: o plugin ainda carrega
    EXIT_SYNC_PARTIAL = 3
    LISTING_ERROR_REASON = "listing-error"

console = get_console()
logger = logging.getLogger(__name__)


def _out(text: str) -> None:
    """Imprime texto literal no console Rich compartilhado (sem markup/quebra)."""
    console.print(text, markup=False, highlight=False, emoji=False, soft_wrap=True)


# O SDK espera ``alias -> lista de grupos`` (string crua viraria ``list("x")``).
ALIASES: dict[str, list[str]] = GROUP_ALIASES
resolve_groups = make_resolve_groups(GROUPS, ALIASES)


def ckan_modified(entry: dict[str, Any]) -> dt.datetime | None:
    """``last_modified`` do recurso no CKAN (``remote_modified``), em UTC.

    O CKAN publica ISO 8601 sem fuso (UTC). Valores ausentes ou ilegíveis
    retornam ``None``.
    """
    raw = entry.get("remote_modified")
    if not raw:
        return None
    try:
        value = dt.datetime.fromisoformat(str(raw))
    except ValueError:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=dt.UTC)
    return value.astimezone(dt.UTC)


def _ckan_size(entry: dict[str, Any]) -> int | None:
    """Tamanho em bytes do recurso no CKAN, ou ``None`` se ausente/inválido."""
    try:
        size = int(entry.get("remote_size"))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return size if size > 0 else None


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Caminho local de uma entry.

    O carimbo é a data real do arquivo (``Last-Modified`` do HEAD) quando ela
    é informada; senão, a data do CKAN (``remote_modified``, que viaja na entry
    e sobrevive ao plano JSON); só em último caso, hoje. Assim o HEAD falho não
    gera ``@<hoje>``.
    """
    stamp = last_modified
    if stamp is None:
        ckan = ckan_modified(entry)
        stamp = ckan.date() if ckan is not None else None
    return DataRepository(output_dir).path_for_entry(entry, last_modified=stamp)


# Grupos que só têm pacotes "listed" (catalogados, nunca baixados): vazios por
# desenho. Os que baixam (teses, programas, cursos) continuam falhando se esvaziarem.
EXPECTED_EMPTY_GROUPS = (
    "pessoas",
    "producao",
    "projetos",
    "bolsas",
    "formacao-professores",
    "fomento",
    "periodicos",
    "gestao",
)

# O servidor da CAPES é lento e instável: responde 503 sob carga, às vezes só
# envia os cabeçalhos depois de minutos (o proxy devolve 504 aos ~300 s) e
# entrega os CSVs de teses (~450 MB cada) a dezenas de KB/s ou poucas centenas
# de KB/s, sem aceitar ``Range`` (não há retomada: toda falha recomeça do zero).
# Por isso o orçamento de download é pensado por arquivo, não por requisição:
# - ``DOWNLOAD_READ_TIMEOUT`` é o tempo máximo SEM RECEBER BYTES (o timeout do
#   httpx é de leitura por chunk, não do download inteiro). Cobre a espera pelo
#   504 do proxy (~300 s) e pausas no meio do corpo; o core não impõe teto total
#   ao download (sem ``HostPolicy.deadline``), então um arquivo de ~20 min conclui.
# - ``DOWNLOAD_ATTEMPTS``: 6 em vez de 8. Cada tentativa que cai no meio do corpo
#   pode custar ~20 min; 6 * (20 min + espera) já passam do tempo limite da
#   rodada (2 h, 7200 s), então no pior caso (todas as tentativas caindo no meio
#   do corpo) o tempo limite corta a rodada antes de as tentativas acabarem e a
#   coleta recomeça na rodada seguinte. 8 tentativas só aumentariam o desperdício.
#   As que falham nos cabeçalhos custam no máximo ~5 min, e aí as 6 cabem.
# - ``DOWNLOAD_RETRY_DELAY`` maior que o padrão do SDK diante de 503/504.
# - ``Accept-Encoding: identity``: com gzip o servidor ora responde com
#   ``Content-Length``, ora em HTTP/1.1 chunked sem tamanho (medido em
#   2026-11-10), o que tira a verificação de tamanho do download; sem gzip o
#   corpo vem sempre com o tamanho do CSV.
# Tempo, tentativas e espera são sobrescrevíveis por ``QUANTILICA_HTTP_TIMEOUT``
# / ``_ATTEMPTS`` / ``_RETRY_DELAY``.
DEFAULT_WORKERS = 2
# HEAD de frescor: curto, para um recurso lento não segurar o ``check``.
PROBE_TIMEOUT = 30.0
PROBE_ATTEMPTS = 2
PROBE_RETRY_DELAY = 1.0
DOWNLOAD_READ_TIMEOUT = 600.0
DOWNLOAD_ATTEMPTS = 6
DOWNLOAD_RETRY_DELAY = 30.0


def _build_client() -> HttpClient:
    client = default_client()
    if "QUANTILICA_HTTP_TIMEOUT" not in os.environ:
        client.timeout = max(client.timeout, DOWNLOAD_READ_TIMEOUT)
    if "QUANTILICA_HTTP_ATTEMPTS" not in os.environ:
        client.attempts = DOWNLOAD_ATTEMPTS
    if "QUANTILICA_HTTP_RETRY_DELAY" not in os.environ:
        client.retry_base_delay = max(client.retry_base_delay, DOWNLOAD_RETRY_DELAY)
    client.headers = {**client.headers, "Accept-Encoding": "identity"}
    return apply_address_family(client)


def _so_descoberta_com_outros_verificados(
    recorder: Any, from_plan: Path | None
) -> bool:
    """Os erros do ``sync --from-plan`` são só de descoberta e o plano tem outro grupo?

    Outro grupo verificado é um item do plano com ação ``download`` ou
    ``skip-up-to-date``; o item de ``listing-error`` não conta.
    """
    if from_plan is None:
        return False
    erros = list(recorder.errors or [])
    if not erros or not all(str(e[0]).startswith("descoberta:") for e in erros):
        return False
    try:
        plano = CheckPlan.from_json(Path(from_plan).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return any(
        item.action in ("download", "skip-up-to-date")
        and item.reason != LISTING_ERROR_REASON
        for item in plano.items
    )


class CapesApp(FetcherApp):
    """``FetcherApp`` da CAPES, com a falha de um grupo descoberto isolada.

    Bolsistas da UAB, ofertas da UAB, contratos, licitações e ProEB descobrem o que
    baixar numa consulta ao CKAN. Se essa consulta de um deles falha (portal em 503,
    tema vazio, arquivo do ProEB renomeado), os outros grupos, em especial teses,
    programas e cursos, seguem listados e baixados; o grupo que falhou fica visível:

    - erro no log, com a causa, na hora da listagem;
    - ``sync``: um erro ``descoberta:<grupo>`` com a causa soma-se aos do
      ``download_datasets``, e o comando sai 3 (coleta parcial: algum outro grupo foi
      baixado ou verificado em dia) ou 1 (nenhum grupo foi verificado: o grupo pedido
      sozinho falhou, ou todos falharam), com a causa;
    - ``check``: um item ``skip-unavailable`` com motivo ``listing-error`` no plano,
      que o ``sync --from-plan`` conta como erro.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        #: grupo -> causa da falha de descoberta vista ao listar os grupos pedidos.
        self._falhas_descoberta: dict[str, str] = {}
        self.list_datasets = self.listar_grupo

    def listar_grupo(self, group: str) -> list[dict[str, Any]]:
        """``list_datasets`` que anota, sem interromper, a falha de um grupo."""
        falhas: dict[str, str] = {}
        entries = _list_datasets(group, falhas=falhas)
        self._falhas_descoberta.update(falhas)
        return entries

    def _falhas_pendentes(self) -> dict[str, str]:
        """Entrega as falhas de descoberta anotadas e zera a memória."""
        falhas, self._falhas_descoberta = self._falhas_descoberta, {}
        return falhas

    def download_datasets(
        self,
        entries: list[dict[str, Any]],
        output_dir: Path,
        workers: int = 4,
        *,
        force: bool = False,
    ) -> tuple[int, int, list[tuple[str, str]]]:
        """Baixa as entradas e soma aos erros as falhas de descoberta pendentes."""
        falhas = self._falhas_pendentes()
        downloaded, total, errors = super().download_datasets(
            entries, output_dir, workers, force=force
        )
        erros = [
            (f"descoberta:{grupo}", causa) for grupo, causa in sorted(falhas.items())
        ]
        return downloaded, total + len(erros), [*errors, *erros]

    def _run_sync(self, recorder: Any, **kwargs: Any) -> None:
        """Corpo do ``sync``, com a falha de descoberta sempre como coleta parcial.

        - Sem download não há ``download_datasets`` para somar o erro: o ``--dry-run``
          direto lista o que os outros grupos baixariam e sai 3.
        - O ``sync --from-plan`` de uma noite sem arquivo novo só tem itens em dia e o
          ``listing-error``: o SDK conta ``downloaded == 0`` e sai 1 (falha). Se os
          únicos erros são ``descoberta:*`` e o plano verificou algum outro grupo
          (baixado ou em dia), a saída é 3, como no ``sync`` direto; se nenhum grupo
          foi verificado, segue 1. O resumo JSON acompanha: ``partial``, não ``failed``.

        Depende de ``FetcherApp._run_sync(recorder, *, dry_run, from_plan, ...)``,
        coberto por um teste de assinatura.
        """
        try:
            super()._run_sync(recorder, **kwargs)
        except typer.Exit as exc:
            if exc.exit_code == 1 and _so_descoberta_com_outros_verificados(
                recorder, kwargs.get("from_plan")
            ):
                raise typer.Exit(EXIT_SYNC_PARTIAL) from None
            raise
        if not kwargs.get("dry_run"):
            return
        falhas = self._falhas_pendentes()
        if not falhas:
            return
        erros = [
            (f"descoberta:{grupo}", causa) for grupo, causa in sorted(falhas.items())
        ]
        recorder.errors = [*(recorder.errors or []), *erros]
        _out(f"{len(erros)} falha(s) de descoberta:")
        for ident, causa in erros:
            _out(f"  {ident}: {causa}")
        raise typer.Exit(EXIT_SYNC_PARTIAL)

    def check_datasets(
        self,
        entries: list[dict[str, Any]],
        output_dir: Path,
        workers: int = 4,
    ) -> CheckPlan:
        """Verifica o frescor; o grupo que não pôde ser listado vira item do plano."""
        falhas = self._falhas_pendentes()
        plan = super().check_datasets(entries, output_dir, workers)
        if not falhas:
            return plan
        itens = [
            CheckPlanItem(
                dataset=grupo,
                id=f"descoberta:{grupo}",
                url=f"{CAPES_CKAN_URL}/api/3/action/package_search",
                partition=None,
                local_path="",
                remote_etag=None,
                remote_last_modified=None,
                remote_size=None,
                local_exists=False,
                action="skip-unavailable",
                reason=LISTING_ERROR_REASON,
                entry={
                    "group": grupo,
                    "id": f"descoberta:{grupo}",
                    "url": f"{CAPES_CKAN_URL}/api/3/action/package_search",
                    "error": causa,
                },
            )
            for grupo, causa in sorted(falhas.items())
        ]
        return replace(plan, items=[*plan.items, *itens])


fetcher = CapesApp(
    name="capes",
    help="Coletor e conversor Lake Hive de dados da pós-graduação e teses da CAPES",
    info=FetcherInfo(
        id="capes",
        nome="CAPES - Pós-Graduação e Teses",
        orgao="Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)",
        licenca="Creative Commons Atribuição (CC BY)",
        homepage="https://dadosabertos.capes.gov.br",
        cadencia="yearly",
        dominio="educacao",
    ),
    groups_dict=GROUPS,
    aliases_dict=ALIASES,
    list_datasets=_list_datasets,
    path_builder=path_builder,
    default_output=Path("/data/capes"),
    client=_build_client(),
    freshness_policy=FreshnessPolicy.HEAD_FALLBACK_GET,
    # Grupos só com pacotes "listed": catalogados, sem arquivo para baixar.
    expected_empty_groups=EXPECTED_EMPTY_GROUPS,
)


def _http_date(moment: dt.datetime) -> str:
    return email.utils.format_datetime(moment, usegmt=True)


def _probe_head(url: str) -> Any:
    """HEAD rápido (poucas tentativas) para recursos sem tamanho no CKAN."""
    # Cliente padrão do host (``QUANTILICA_HTTP_*``, SSL, CA) com orçamento curto.
    # O orçamento vai ANTES do ``with``: o ``__enter__`` monta o cliente httpx com o
    # timeout que o objeto tem naquele momento, e mudá-lo depois não o alcança.
    client = default_client()
    client.timeout = PROBE_TIMEOUT
    client.attempts = PROBE_ATTEMPTS
    client.retry_base_delay = PROBE_RETRY_DELAY
    apply_address_family(client)
    with client:
        return client.head(url)


def _capes_check_entry(entry: dict[str, Any], output_dir: Path) -> CheckPlanItem:
    """Veredito de frescor com um HEAD curto por recurso.

    O HEAD (2 tentativas, 30 s) fornece tamanho, ETag e ``Last-Modified``; o
    carimbo do caminho é a data do ``Last-Modified``, como no download. Se o
    HEAD falhar, valem tamanho e data do CKAN (``remote_modified``): o caminho
    continua estável e a ação é ``download``. Sem nenhum dos dois, cai no check
    genérico do SDK.
    """
    ckan = ckan_modified(entry)
    dataset = str(entry.get("group") or entry.get("id") or "datasets")
    try:
        head = _probe_head(str(entry["url"]))
    except HttpStatusError as exc:
        if exc.status_code == 404:
            local = path_builder(output_dir, entry, None)
            return _item(
                entry,
                dataset,
                local,
                local.exists(),
                None,
                None,
                None,
                "skip-unavailable",
                "remote-404",
            )  # noqa: E501
        failure = f"metadata-unavailable: {exc}"
    except Exception as exc:  # noqa: BLE001 - metadata best effort
        failure = f"metadata-unavailable: {exc}"
    else:
        raw_lm = head.headers.get("Last-Modified")
        try:
            size = int(head.headers.get("Content-Length") or 0) or None
        except ValueError:
            size = None
        local = path_builder(output_dir, entry, _parse_http_date(raw_lm))
        exists = local.exists() or manifest_sidecar_path(local).exists()
        action, reason = (
            ("skip-up-to-date", "local-fresh")
            if exists
            else ("download", "not-present")
        )
        return _item(
            entry,
            dataset,
            local,
            exists,
            head.headers.get("ETag"),
            size,
            raw_lm,
            action,
            reason,
        )  # noqa: E501

    if ckan is None:
        return FetcherApp.check_entry(fetcher, entry, output_dir)
    local = path_builder(output_dir, entry, None)
    exists = local.exists() or manifest_sidecar_path(local).exists()
    return _item(
        entry,
        dataset,
        local,
        exists,
        None,
        _ckan_size(entry),
        _http_date(ckan),
        "download",
        failure,
    )  # noqa: E501


def _parse_http_date(value: str | None) -> dt.date | None:
    if not value:
        return None
    try:
        return email.utils.parsedate_to_datetime(value).astimezone(dt.UTC).date()
    except (TypeError, ValueError):
        return None


def _item(
    entry: dict[str, Any],
    dataset: str,
    local: Path,
    exists: bool,
    etag: str | None,
    size: int | None,
    last_modified: str | None,
    action: str,
    reason: str,
) -> CheckPlanItem:
    partition = str(entry["year"]) if entry.get("year") else None
    return CheckPlanItem(
        dataset=dataset,
        id=str(entry.get("id", "unknown")),
        url=str(entry["url"]),
        partition=partition,
        local_path=str(local),
        remote_etag=etag,
        remote_last_modified=last_modified,
        remote_size=size,
        local_exists=exists,
        action=action,
        reason=reason,
        entry=dict(entry),
    )


fetcher.check_entry = _capes_check_entry  # type: ignore[method-assign]


def _default_sync_workers(workers: int) -> None:
    """Muda o padrão de ``--workers`` do ``sync`` (o servidor limita a carga)."""
    for command in fetcher.app.registered_commands:
        callback = command.callback
        if command.name == "sync" and callback is not None:
            if callback.__defaults__ is None:
                continue
            code = callback.__code__
            names = code.co_varnames[: code.co_argcount]
            defaults = list(callback.__defaults__)
            offset = len(names) - len(defaults)
            if "workers" in names:
                defaults[names.index("workers") - offset] = workers
                callback.__defaults__ = tuple(defaults)


_default_sync_workers(DEFAULT_WORKERS)


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos de capes para o lake Hive (Parquet)."""
    try:
        from capes_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install capes --extra analysis"
        ) from exc
    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


def catalogo(
    grupo: str | None = typer.Argument(None, help="Grupo, alias ou macro-alias"),
    tier: str | None = typer.Option(None, help="r1 (baixa hoje) ou listed"),
    as_json: bool = typer.Option(False, "--json", help="Saída em JSON"),
) -> None:
    """Mostra o catálogo completo de pacotes (R1 e listados, sem rede)."""
    rows = catalog_rows(grupo, tier)
    if as_json:
        _out(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        _out(
            f"{row['group']:<21} {row['tier']:<6} "
            f"{row['era_start']}-{row['era_end']} csv={row['n_csv']:<3} {row['slug']}"
        )
    n_r1 = sum(1 for r in rows if r["tier"] == "r1")
    _out(f"\n{len(rows)} pacote(s): {n_r1} R1, {len(rows) - n_r1} listados.")


def discover_cmd(
    as_json: bool = typer.Option(False, "--json", help="Saída em JSON"),
    fail_on_change: bool = typer.Option(
        False, "--fail-on-change", help="Sai com código 1 se houver novidade"
    ),
) -> None:
    """Detecta pacotes novos ou removidos no CKAN da CAPES (servidor lento)."""
    from .discover import discover

    try:
        report = discover()
    except Exception as exc:  # noqa: BLE001 - falha é erro, nunca "sem novidades"
        _out(f"Não consegui ler o CKAN da CAPES: {type(exc).__name__}: {exc}")
        raise typer.Exit(2) from None
    if as_json:
        _out(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        _out(f"{report.known} pacote(s) do catálogo encontrados no CKAN.")
        for pkg in report.new_packages:
            _out(f"NOVO     {pkg['slug']}")
        for slug in report.removed_packages:
            _out(f"REMOVIDO NA FONTE {slug} (bruto mantido)")
        for origem in report.missing_origins:
            _out(
                f"ORIGEM AUSENTE {origem['dataset']}: {origem['motivo']} "
                f"({origem['pacote']})"
            )
        if not report.has_changes:
            _out("Sem novidades em relação ao catálogo.")
    if fail_on_change and report.has_changes:
        raise typer.Exit(1)


fetcher.attach_command(catalogo, name="catalogo")
fetcher.attach_command(discover_cmd, name="discover")
fetcher.command_convert(convert)
fetcher.command_pipeline(convert)


app = fetcher.app
