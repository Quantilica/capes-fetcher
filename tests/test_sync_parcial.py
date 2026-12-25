"""Falha de um grupo descoberto não derruba os outros grupos (CKAN simulado, sem rede).

Bolsistas da UAB, ofertas da UAB, contratos, licitações e ProEB descobrem o que baixar
numa consulta ao CKAN. Quando essa consulta falha, teses, programas e cursos (lista
fixa de pacotes) continuam listados e baixados, o grupo que falhou fica visível (erro
com a causa no log e na saída) e o comando sai com o código de coleta parcial.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import httpx2
import pytest
from quantilica.core.exceptions import CkanError
from quantilica.core.http import HttpClient
from test_catalog_temas import (
    PACOTE_PROEB,
    TEMA_CONTRATOS,
    TEMA_LICITACOES,
    TEMA_OFERTAS,
    TEMA_UAB,
    FakeCkan,
    _csv_xlsx,
    _package,
    contratos_packages,
    licitacoes_packages,
    ofertas_packages,
    uab_packages,
)
from typer.testing import CliRunner

from capes_fetcher import catalog, plugin
from capes_fetcher.catalog import list_datasets
from capes_fetcher.client import CapesClient
from capes_fetcher.constants import CURSOS_PACKAGES, PROGRAMAS_PACKAGES, TESES_PACKAGES

FIXOS = [*TESES_PACKAGES, *PROGRAMAS_PACKAGES, *CURSOS_PACKAGES]
GRUPOS_QUE_BAIXAM = [
    "teses",
    "programas",
    "cursos",
    "bolsistas-uab",
    "ofertas-uab",
    "contratos",
    "licitacoes",
    "bolsistas-proeb",
]
# arquivos de cada grupo no CKAN simulado (CSV de uab_packages() e companhia)
POR_GRUPO = {
    "fixos": 10,
    "bolsistas-uab": 10,
    "ofertas-uab": 13,
    "contratos": 5,
    "licitacoes": 2,
    "bolsistas-proeb": 1,
}
TOTAL = sum(POR_GRUPO.values())
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def pacotes_fixos() -> list[dict[str, Any]]:
    """Um CSV por pacote de teses, programas e cursos (a lista fixa do catálogo)."""
    return [
        _package(
            slug,
            _csv_xlsx(
                f"BR-CAPES-{slug}-2024".upper(), f"{slug}-2024", "2025-01-01T00:00:00"
            ),
        )
        for slug in FIXOS
    ]


class CkanInstavel(FakeCkan):
    """``FakeCkan`` que também serve a lista fixa e falha sob comando."""

    def __init__(self) -> None:
        super().__init__(
            {
                TEMA_UAB: uab_packages(),
                TEMA_OFERTAS: ofertas_packages(),
                TEMA_CONTRATOS: contratos_packages(),
                TEMA_LICITACOES: licitacoes_packages(),
                "fixos": pacotes_fixos(),
            }
        )
        self.busca_com_status: dict[str, int] = {}
        self.show_com_status: set[str] = set()

    def chamadas(self, acao: str) -> list[httpx2.Request]:
        return [r for r in self.requests if r.url.path.endswith(f"/{acao}")]

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        if request.url.path.endswith("/package_search"):
            tema = request.url.params.get("fq", "").removeprefix("groups:")
            if tema in self.busca_com_status:
                self.requests.append(request)
                return httpx2.Response(
                    self.busca_com_status[tema], json={"success": False}
                )
        if request.url.path.endswith("/package_show"):
            if request.url.params.get("id") in self.show_com_status:
                self.requests.append(request)
                return httpx2.Response(503, json={"success": False})
        return super().__call__(request)


@pytest.fixture
def ckan(monkeypatch: pytest.MonkeyPatch) -> CkanInstavel:
    server = CkanInstavel()

    def make_client() -> CapesClient:
        http = HttpClient(
            attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(server)
        )
        return CapesClient(client=http)

    monkeypatch.setattr(catalog, "CapesClient", make_client)
    monkeypatch.setattr(plugin.fetcher, "_falhas_descoberta", {}, raising=False)
    return server


def rodar(*args: str, **kwargs: Any) -> Any:
    return CliRunner().invoke(plugin.app, list(args), **kwargs)


def listados(saida: str) -> int:
    """Quantos arquivos o ``--dry-run`` diz ter listado."""
    achado = re.search(r"(\d+) arquivo\(s\) listado", ANSI.sub("", saida))
    assert achado, saida
    return int(achado.group(1))


def conferir_fixos_listados(saida: str, *, total: int) -> None:
    """Teses, programas e cursos estão na tabela do dry-run, com os demais grupos."""
    texto = ANSI.sub("", saida)
    for grupo in ("teses", "programas", "cursos"):
        assert re.search(rf"│ {grupo}\s+│", texto), grupo
    assert listados(saida) == total


def dry_run_sem_grupo() -> Any:
    """O ``sync --dry-run`` de todos os grupos que baixam."""
    return rodar("sync", "--dry-run", *GRUPOS_QUE_BAIXAM)


# --- os quatro cenários da revisão e o que sai em cada um ------------------------


def sem(grupo: str) -> int:
    return TOTAL - POR_GRUPO[grupo]


def test_sem_falha_lista_tudo_e_sai_0(ckan: CkanInstavel) -> None:
    resultado = dry_run_sem_grupo()
    assert resultado.exit_code == 0, resultado.output
    conferir_fixos_listados(resultado.output, total=TOTAL)


def test_503_no_tema_de_licitacoes(ckan: CkanInstavel) -> None:
    ckan.busca_com_status[TEMA_LICITACOES] = 503
    resultado = dry_run_sem_grupo()
    conferir_fixos_listados(resultado.output, total=sem("licitacoes"))
    saida = ANSI.sub("", resultado.output)
    assert "licitacoes" in saida and "package_search" in saida
    assert resultado.exit_code == 3, resultado.output


def test_tema_vazio(ckan: CkanInstavel) -> None:
    ckan.temas[TEMA_LICITACOES] = []
    resultado = dry_run_sem_grupo()
    conferir_fixos_listados(resultado.output, total=sem("licitacoes"))
    assert TEMA_LICITACOES in ANSI.sub("", resultado.output)
    assert resultado.exit_code == 3, resultado.output


def test_503_na_origem_do_proeb(ckan: CkanInstavel) -> None:
    """O tema da UAB não foi pedido: o pacote hospedeiro vem do package_show."""
    ckan.show_com_status.add(PACOTE_PROEB)
    resultado = rodar(
        "sync", "--dry-run", "teses", "programas", "cursos", "bolsistas-proeb"
    )
    conferir_fixos_listados(resultado.output, total=POR_GRUPO["fixos"])
    assert "bolsistas-proeb" in ANSI.sub("", resultado.output)
    assert resultado.exit_code == 3, resultado.output


def test_arquivo_do_proeb_renomeado(ckan: CkanInstavel) -> None:
    pacote = next(p for p in ckan.temas[TEMA_UAB] if p["name"] == PACOTE_PROEB)
    for recurso in pacote["resources"]:
        recurso["url"] = recurso["url"].replace("proeb", "mestrados")
    resultado = dry_run_sem_grupo()
    saida = ANSI.sub("", resultado.output)
    # sem o arquivo do ProEB, o bolsistas-uab passa a listar o arquivo renomeado
    conferir_fixos_listados(resultado.output, total=sem("bolsistas-proeb") + 1)
    assert "bolsistas-proeb" in saida and "discover" in saida
    assert resultado.exit_code == 3, resultado.output


def test_grupo_pedido_sozinho_que_falha_sai_1_com_a_causa(ckan: CkanInstavel) -> None:
    ckan.busca_com_status[TEMA_LICITACOES] = 503
    resultado = rodar("sync", "--dry-run", "licitacoes")
    saida = ANSI.sub("", resultado.output)
    assert "package_search" in saida
    assert resultado.exit_code == 1, resultado.output


# --- sync de verdade e check: o código de saída e o plano -------------------------


@pytest.fixture
def rede_simulada(ckan: CkanInstavel, monkeypatch: pytest.MonkeyPatch) -> CkanInstavel:
    """O download do ``sync`` passa pelo servidor simulado."""
    http = HttpClient(
        attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(ckan)
    )
    monkeypatch.setattr(plugin.fetcher, "client", http)
    return ckan


def test_sync_com_falha_parcial_baixa_os_outros_e_sai_3(
    rede_simulada: CkanInstavel, tmp_path: Path
) -> None:
    rede_simulada.busca_com_status[TEMA_LICITACOES] = 503
    resumo = tmp_path / "resumo.json"
    resultado = rodar(
        "sync",
        "-o",
        str(tmp_path / "bruto"),
        "--summary-json",
        str(resumo),
        *GRUPOS_QUE_BAIXAM,
    )
    assert resultado.exit_code == 3, resultado.output
    baixados = {p.parent.name for p in (tmp_path / "bruto").rglob("*.csv")}
    assert {
        "teses",
        "programas",
        "cursos",
        "bolsistas-uab",
        "bolsistas-proeb",
    } <= baixados
    assert "licitacoes" not in baixados
    erros = json.loads(resumo.read_text(encoding="utf-8"))["errors"]
    assert [e["id"] if isinstance(e, dict) else e[0] for e in erros] == [
        "descoberta:licitacoes"
    ]
    assert "package_search" in ANSI.sub("", resultado.output)


def test_check_poe_a_falha_no_plano_e_lista_os_outros(
    ckan: CkanInstavel, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def sem_head(url: str) -> Any:
        raise OSError("sem rede")

    monkeypatch.setattr(plugin, "_probe_head", sem_head)
    ckan.busca_com_status[TEMA_LICITACOES] = 503
    plano = tmp_path / "plano.json"
    resultado = rodar(
        "check", "--out", str(plano), "-o", str(tmp_path / "bruto"), *GRUPOS_QUE_BAIXAM
    )
    assert resultado.exit_code == 0, resultado.output
    itens = json.loads(plano.read_text(encoding="utf-8"))["items"]
    assert len(itens) == sem("licitacoes") + 1
    [falha] = [i for i in itens if i["reason"] == "listing-error"]
    assert (falha["action"], falha["id"], falha["dataset"]) == (
        "skip-unavailable",
        "descoberta:licitacoes",
        "licitacoes",
    )
    assert "package_search" in falha["entry"]["error"]
    assert {i["dataset"] for i in itens if i["action"] == "download"} >= {
        "teses",
        "programas",
        "cursos",
    }


def test_sync_from_plan_conta_o_grupo_que_falhou_e_baixa_os_outros(
    rede_simulada: CkanInstavel, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Ponta a ponta: o ``check`` registra a falha e o ``sync --from-plan`` a conta."""

    def sem_head(url: str) -> Any:
        raise OSError("sem rede")

    monkeypatch.setattr(plugin, "_probe_head", sem_head)
    rede_simulada.busca_com_status[TEMA_LICITACOES] = 503
    bruto = tmp_path / "bruto"
    plano = tmp_path / "plano.json"
    resumo = tmp_path / "resumo.json"
    verificado = rodar(
        "check", "--out", str(plano), "-o", str(bruto), *GRUPOS_QUE_BAIXAM
    )
    assert verificado.exit_code == 0, verificado.output

    resultado = rodar(
        "sync",
        "--from-plan",
        str(plano),
        "-o",
        str(bruto),
        "--summary-json",
        str(resumo),
    )

    assert resultado.exit_code == 3, resultado.output
    baixados = {p.parent.name for p in bruto.rglob("*.csv")}
    assert {"teses", "programas", "cursos", "bolsistas-uab", "ofertas-uab"} <= baixados
    assert "licitacoes" not in baixados
    erros = json.loads(resumo.read_text(encoding="utf-8"))["errors"]
    assert [e["id"] if isinstance(e, dict) else e[0] for e in erros] == [
        "descoberta:licitacoes"
    ]
    assert "package_search" in ANSI.sub("", resultado.output)


# --- a biblioteca segue falhando alto sem ``falhas`` ------------------------------


def test_list_datasets_sem_falhas_levanta(ckan: CkanInstavel) -> None:
    ckan.temas[TEMA_LICITACOES] = []
    with pytest.raises(CkanError, match=TEMA_LICITACOES):
        list_datasets("licitacoes")


def test_list_datasets_com_falhas_isola_so_os_grupos_descobertos(
    ckan: CkanInstavel,
) -> None:
    ckan.temas[TEMA_LICITACOES] = []
    falhas: dict[str, str] = {}
    achados = list_datasets("institucional", falhas=falhas)
    assert {e["group"] for e in achados} == {"contratos"}
    assert list(falhas) == ["licitacoes"] and "CkanError" in falhas["licitacoes"]
    # os de lista fixa continuam falhando alto, mesmo com ``falhas``
    ckan.show_com_status.add(TESES_PACKAGES[0])
    with pytest.raises(CkanError):
        list_datasets("teses", falhas=falhas)
