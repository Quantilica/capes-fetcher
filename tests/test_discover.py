"""Testes do ``discover`` da CAPES com package_list/package_search gravados."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from capes_fetcher.discover import discover

FIXTURES = Path(__file__).parent / "fixtures"


def _names() -> list[str]:
    return json.loads((FIXTURES / "package_list.json").read_text(encoding="utf-8"))


def test_package_list_atual_nao_tem_novidade() -> None:
    report = discover(_names())
    assert report.known == 91
    assert not report.has_changes


def test_detecta_era_nova_e_pacote_removido() -> None:
    names = _names()
    names.remove("2017-a-2020-servidores-da-capes")
    names.append("2025-a-2028-catalogo-de-teses-e-dissertacoes-brasil")
    report = discover(names)
    assert [p["slug"] for p in report.new_packages] == [
        "2025-a-2028-catalogo-de-teses-e-dissertacoes-brasil"
    ]
    assert report.removed_packages == ["2017-a-2020-servidores-da-capes"]


def test_package_search_amostra_sem_crescimento() -> None:
    packages = json.loads(
        (FIXTURES / "package_search_amostra.json").read_text(encoding="utf-8")
    )["packages"]
    report = discover(packages)
    assert report.new_packages == []
    assert report.known == 3
    assert report.grown_packages == {}


def test_resposta_vazia_vira_erro() -> None:
    with pytest.raises(RuntimeError, match="não devolveu pacotes"):
        discover([])


def test_fonte_de_antes_de_2026_11_28_contra_o_catalogo_novo() -> None:
    """O inverso do achado de 28/11: a fonte antiga aparece como novos e removidos."""
    names = _names()
    for slug in (
        "2021-a-2025-servidores-da-capes",
        "2023-a-2025-projetos-de-cooperacao-internacional-pesquisa-scba",
        "2023-a-2025-contratos-realizados-pela-capes",
        "2023-a-2025-licitacoes-da-capes",
    ):
        names.remove(slug)
    names += [
        "2021-a-2025-dotacao-e-execucao-orcamentaria-da-capes",
        "2023-a-2025-bolsas-dos-mestrados-profissionais-em-rede-nacional-proeb",
    ]
    report = discover(names)
    assert [p["slug"] for p in report.new_packages] == names[-2:]
    assert sorted(report.removed_packages) == [
        "2021-a-2025-servidores-da-capes",
        "2023-a-2025-contratos-realizados-pela-capes",
        "2023-a-2025-licitacoes-da-capes",
        "2023-a-2025-projetos-de-cooperacao-internacional-pesquisa-scba",
    ]


def test_achado_de_2026_12_25_entra_no_catalogo() -> None:
    """O discover de 25/12 achou três pacotes; com eles no catálogo, nada resta."""
    names = _names()
    novos = [
        "2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab",
        "2023-a-2025-contratos-realizados-pela-capes",
        "2023-a-2025-licitacoes-da-capes",
    ]
    assert all(n in names for n in novos)
    report = discover(names)
    assert report.new_packages == [] and report.removed_packages == []


def test_comando_discover_fonte_fora_do_ar_sai_2_com_a_causa(monkeypatch) -> None:
    from typer.testing import CliRunner

    from capes_fetcher import discover as d
    from capes_fetcher import plugin

    def falha(*args, **kwargs):
        raise TimeoutError("package_list demorou demais")

    monkeypatch.setattr(d, "discover", falha)
    r = CliRunner().invoke(plugin.app, ["discover", "--json"])
    assert r.exit_code == 2
    assert "package_list demorou demais" in r.output


def test_comando_discover_com_novidade_e_json(monkeypatch) -> None:
    from typer.testing import CliRunner

    from capes_fetcher import discover as d
    from capes_fetcher import plugin

    nomes = _names() + ["2025-a-2028-servidores-da-capes"]
    monkeypatch.setattr(d, "discover", lambda: discover(nomes))
    r = CliRunner().invoke(plugin.app, ["discover", "--json"])
    assert r.exit_code == 0, r.output
    dados = json.loads(r.output)
    assert dados["has_changes"] is True and dados["known"] == 91
    assert [p["slug"] for p in dados["new_packages"]] == [
        "2025-a-2028-servidores-da-capes"
    ]
    assert (
        CliRunner().invoke(plugin.app, ["discover", "--fail-on-change"]).exit_code == 1
    )


# --- origem do bolsistas-proeb ------------------------------------------------------

PACOTE_PROEB = "2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab"


def _pacote_proeb(*arquivos: str) -> dict:
    return {
        "name": PACOTE_PROEB,
        "resources": [
            {"format": "CSV", "url": f"https://x/download/{nome}"} for nome in arquivos
        ],
    }


class _ClienteSimulado:
    """Só o ``package_show`` que a conferência da origem usa."""

    def __init__(self, pacote: dict | None) -> None:
        self.pacote = pacote
        self.chamadas: list[str] = []

    def package_show(self, package_id: str) -> dict:
        self.chamadas.append(package_id)
        assert self.pacote is not None
        return self.pacote


def test_origem_do_proeb_presente_nao_e_achado() -> None:
    pacote = _pacote_proeb(
        "br-capes-bolsistas-uab-2024-2025-10-01.csv",
        "br-capes-bolsas-proeb-2025-2026-10-01.csv",
    )
    report = discover([pacote])
    assert report.missing_origins == []


def test_origem_do_proeb_sem_o_arquivo_e_achado() -> None:
    """A CAPES corrigiu o pacote: o arquivo do ProEB saiu e a origem some."""
    pacote = _pacote_proeb("br-capes-bolsistas-uab-2025-2026-10-01.csv")
    report = discover([pacote])
    assert [o["dataset"] for o in report.missing_origins] == ["bolsistas-proeb"]
    assert report.missing_origins[0]["pacote"] == PACOTE_PROEB
    assert "proeb" in report.missing_origins[0]["motivo"]
    assert report.has_changes
    assert report.to_dict()["missing_origins"] == report.missing_origins


def test_origem_do_proeb_com_pacote_ausente_e_achado_sem_rede() -> None:
    names = [n for n in _names() if n != PACOTE_PROEB]
    report = discover(names)
    assert report.removed_packages == [PACOTE_PROEB]
    assert [o["motivo"] for o in report.missing_origins] == [
        "o pacote não está mais no CKAN"
    ]


def test_origem_so_com_nomes_consulta_o_pacote_quando_ha_cliente() -> None:
    cliente = _ClienteSimulado(
        _pacote_proeb("br-capes-bolsistas-uab-2025-2026-10-01.csv")
    )
    report = discover(_names(), client=cliente)  # type: ignore[arg-type]
    assert cliente.chamadas == [PACOTE_PROEB]
    assert [o["dataset"] for o in report.missing_origins] == ["bolsistas-proeb"]
    ok = _ClienteSimulado(_pacote_proeb("br-capes-bolsas-proeb-2025-2026-10-01.csv"))
    assert discover(_names(), client=ok).missing_origins == []  # type: ignore[arg-type]


def test_comando_discover_mostra_a_origem_ausente(monkeypatch) -> None:
    from typer.testing import CliRunner

    from capes_fetcher import discover as d
    from capes_fetcher import plugin

    pacote = _pacote_proeb("br-capes-bolsistas-uab-2025-2026-10-01.csv")
    monkeypatch.setattr(d, "discover", lambda: discover([pacote]))
    r = CliRunner().invoke(plugin.app, ["discover"])
    assert r.exit_code == 0, r.output
    assert "ORIGEM AUSENTE bolsistas-proeb" in r.output
    assert PACOTE_PROEB in r.output
    assert (
        CliRunner().invoke(plugin.app, ["discover", "--fail-on-change"]).exit_code == 1
    )
