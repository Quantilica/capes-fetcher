"""Bolsistas da UAB, contratos e licitações: eras descobertas pelo tema (sem rede).

O servidor do CKAN é simulado com ``httpx2.MockTransport``: a consulta
``package_search`` com ``fq=groups:<tema>`` devolve os pacotes (uma era cada) e os
downloads devolvem CSVs sintéticos pequenos.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
from pathlib import Path
from typing import Any

import httpx2
import pytest
from quantilica.core.exceptions import CkanError
from quantilica.core.http import HttpClient

from capes_fetcher import catalog
from capes_fetcher.catalog import (
    CATALOG,
    ORIGENS,
    TEMAS,
    catalog_rows,
    list_datasets,
)
from capes_fetcher.client import CapesClient
from capes_fetcher.plugin import path_builder

BASE = "https://dadosabertos.capes.gov.br"
TEMA_UAB = "indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes"
TEMA_OFERTAS = "programa-universidade-aberta-do-brasil-uab"
TEMA_CONTRATOS = "contratos-realizados-pela-capes"
TEMA_LICITACOES = "licitacoes-da-capes"
PACOTE_PROEB = "2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab"


def _resource(fmt: str, name: str, filename: str, modified: str) -> dict[str, Any]:
    return {
        "id": f"id-{filename}",
        "name": name,
        "format": fmt,
        "url": f"{BASE}/dataset/p/resource/r/download/{filename}",
        "size": 1234,
        "last_modified": modified,
    }


def _csv_xlsx(name: str, filename: str, modified: str) -> list[dict[str, Any]]:
    """Um CSV e o XLSX que o duplica, como o CKAN da CAPES publica."""
    return [
        _resource("CSV", name, f"{filename}.csv", modified),
        _resource("XLSX", name, f"{filename}.xlsx", modified),
    ]


def _pdf(slug: str) -> dict[str, Any]:
    return _resource("PDF", "Metadados", f"metadados-{slug}.pdf", "2025-10-01T00:00:00")


def _package(slug: str, resources: list[dict[str, Any]]) -> dict[str, Any]:
    return {"name": slug, "title": slug, "resources": resources}


def uab_packages() -> list[dict[str, Any]]:
    return [
        _package(
            "2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab",
            [
                *_csv_xlsx(
                    "BR-CAPES-BOLSISTAS-UAB-2023-2024-07-01",
                    "br-capes-bolsistas-uab-2023-2024-07-01",
                    "2024-07-01T18:56:30.776334",
                ),
                *_csv_xlsx(
                    "BR-CAPES-BOLSISTAS-UAB-2024-2025-10-01",
                    "br-capes-bolsistas-uab-2024-2025-10-01",
                    "2025-10-01T10:00:00",
                ),
                # o CSV do ano 2025 traz outro conjunto (nome do arquivo do ProEB)
                *_csv_xlsx(
                    "BR-CAPES-BOLSISTAS-UAB-2025-2026-10-01",
                    "br-capes-bolsas-proeb-2025-2026-10-01",
                    "2026-11-12T10:00:00",
                ),
                _pdf("bolsistas-uab-2023-a-2025"),
            ],
        ),
        _package(
            "2021-a-2022-bolsistas-da-universidade-aberta-do-brasil-uab",
            [
                *_csv_xlsx(
                    "BR-CAPES-BOLSISTAS-UAB-2021-2023-07-01",
                    "br-capes-bolsistas-uab-2021-2023-07-01",
                    "2023-07-06T10:00:00",
                ),
                *_csv_xlsx(
                    "BR-CAPES-BOLSISTAS-UAB-2022-2023-07-01",
                    "br-capes-bolsistas-uab-2022-2023-07-01",
                    "2023-07-07T10:00:00",
                ),
            ],
        ),
        _package(
            "2017-a-2020-bolsistas-da-universidade-aberta-do-brasil-uab",
            [
                r
                for ano in (2017, 2018, 2019, 2020)
                for r in _csv_xlsx(
                    f"BR-CAPES-BOLSISTAS-UAB-{ano}-2021-10-01",
                    f"br-capes-bolsistas-uab-{ano}-2021-10-01",
                    "2021-10-20T10:00:00",
                )
            ],
        ),
        _package(
            "bolsistas-da-universidade-aberta-do-brasil-uab-2013-a-2016",
            [
                r
                for ano in (2013, 2014, 2015, 2016)
                for r in _csv_xlsx(
                    f"BR-CAPES-BOLSISTAS-UAB-{ano}-2021-12-01",
                    f"br-capes-bolsistas-uab-{ano}-2021-12-01",
                    "2021-12-10T10:00:00",
                )
            ],
        ),
    ]


def ofertas_packages() -> list[dict[str, Any]]:
    """As quatro eras do tema do programa; o nome do arquivo muda em 2013 a 2016."""
    return [
        _package(
            "2023-a-2025-programa-universidade-aberta-do-brasil-uab",
            [
                *_csv_xlsx(
                    "BR-CAPES-PROGRAMA-UAB-2023-2024-07-01",
                    "br-capes-programa-uab-2023-2024-07-01",
                    "2024-07-01T18:56:30.776334",
                ),
                *_csv_xlsx(
                    "BR-CAPES-PROGRAMA-UAB-2024-2025-10-01",
                    "br-capes-programa-uab-2024-2025-10-01",
                    "2025-10-16T12:00:43.430718",
                ),
                *_csv_xlsx(
                    "BR-CAPES-PROGRAMA-UAB-2025-2026-10-01",
                    "br-capes-programa-uab-2025-2026-10-01",
                    "2026-11-16T18:38:23.510355",
                ),
                _pdf("programa-uab-2023-a-2025"),
            ],
        ),
        _package(
            "2021-a-2022-programa-universidade-aberta-do-brasil-uab",
            [
                r
                for ano in (2021, 2022)
                for r in _csv_xlsx(
                    f"BR-CAPES-PROGRAMA-UAB-{ano}-2023-07-01",
                    f"br-capes-programa-uab-{ano}-2023-07-01",
                    "2023-07-07T21:53:38.807947",
                )
            ],
        ),
        _package(
            "2017-a-2020-programa-universidade-aberta-do-brasil-uab",
            [
                r
                for ano in (2017, 2018, 2019, 2020)
                for r in _csv_xlsx(
                    f"BR-CAPES-PROGRAMA-UAB-{ano}-2021-05-01",
                    f"br-capes-programa-uab-{ano}-2021-05-01",
                    "2021-05-14T20:06:23.054382",
                )
            ],
        ),
        _package(
            "programa-universidade-aberta-do-brasil-uab-2013-a-2016",
            [
                r
                for ano in (2013, 2014, 2015, 2016)
                for r in _csv_xlsx(
                    f"BR-CAPES-DADOS-UAB-{ano}-2019-09-01",
                    f"br-capes-dados-uab-{ano}-2019-09-01",
                    "2019-09-23T13:42:03.927590",
                )
            ],
        ),
    ]


def contratos_packages() -> list[dict[str, Any]]:
    return [
        _package(
            "2023-a-2025-contratos-realizados-pela-capes",
            [
                *_csv_xlsx(
                    "BR-CAPES-CONTRATOS-2023A2024-2025-10-01",
                    "br-capes-contratos-2023a2024-2025-10-01",
                    "2025-10-07T10:00:00",
                ),
                # o arquivo de 2025-2026 tem nome de arquivo diferente do recurso
                *_csv_xlsx(
                    "BR-CAPES-CONTRATOS-2025A2026-2026-10-01",
                    "levantamento-contratos-2025-2026-10-01",
                    "2026-10-26T10:00:00",
                ),
            ],
        ),
        _package(
            "2017-a-2020-contratos-realizados-pela-capes",
            _csv_xlsx(
                "BR-CAPES-CONTRATOS-2017A2020-2021-05-17",
                "br-capes-contratos-2017a2020-2021-05-17",
                "2021-05-19T10:00:00",
            ),
        ),
    ]


def licitacoes_packages() -> list[dict[str, Any]]:
    return [
        _package(
            "2023-a-2025-licitacoes-da-capes",
            [
                *_csv_xlsx(
                    "BR-CAPES-LICITACOES-2023A2024-2025-10-01",
                    "br-capes-licitacoes-2023a2024-2025-10-01",
                    "2025-10-07T10:00:00",
                ),
                *_csv_xlsx(
                    "BR-CAPES-LICITACOES-2025-2026-10-01",
                    "br-capes-licitacoes-2025-2026-10-01",
                    "2026-10-26T10:00:00",
                ),
            ],
        )
    ]


class FakeCkan:
    """Servidor do CKAN simulado: ``package_search`` por tema e downloads."""

    def __init__(self, temas: dict[str, list[dict[str, Any]]]) -> None:
        self.temas = temas
        self.requests: list[httpx2.Request] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        if request.url.path.endswith("/package_show"):
            ident = request.url.params.get("id")
            for pacotes in self.temas.values():
                for pacote in pacotes:
                    if pacote["name"] == ident:
                        return httpx2.Response(
                            200, json={"success": True, "result": pacote}
                        )
            return httpx2.Response(
                404, json={"success": False, "error": {"message": "Not found"}}
            )
        if request.url.path.endswith("/package_search"):
            fq = request.url.params.get("fq", "")
            assert fq.startswith("groups:"), fq
            found = self.temas.get(fq.removeprefix("groups:"), [])
            start = int(request.url.params.get("start", "0"))
            rows = int(request.url.params.get("rows", "10"))
            result = {"count": len(found), "results": found[start : start + rows]}
            return httpx2.Response(200, json={"success": True, "result": result})
        body = f"coluna_a;coluna_b\n1;{request.url.path.rsplit('/', 1)[-1]}\n"
        return httpx2.Response(
            200,
            content=body.encode(),
            headers={"Last-Modified": "Wed, 01 Jan 2025 00:00:00 GMT"},
        )


@pytest.fixture
def ckan(monkeypatch: pytest.MonkeyPatch) -> FakeCkan:
    server = FakeCkan(
        {
            TEMA_UAB: uab_packages(),
            TEMA_OFERTAS: ofertas_packages(),
            TEMA_CONTRATOS: contratos_packages(),
            TEMA_LICITACOES: licitacoes_packages(),
        }
    )

    def make_client() -> CapesClient:
        http = HttpClient(
            attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(server)
        )
        return CapesClient(client=http)

    monkeypatch.setattr(catalog, "_CACHE", {})
    monkeypatch.setattr(catalog, "CapesClient", make_client)
    return server


def test_temas_dos_quatro_conjuntos() -> None:
    assert TEMAS == {
        "bolsistas-uab": TEMA_UAB,
        "ofertas-uab": TEMA_OFERTAS,
        "contratos": TEMA_CONTRATOS,
        "licitacoes": TEMA_LICITACOES,
    }
    for group, tema in TEMAS.items():
        rows = catalog_rows(group)
        assert rows
        assert {r["tema"] for r in rows} == {tema}
        assert {r["tier"] for r in rows} == {"r1"}


def test_catalogo_estatico_dos_quatro_temas() -> None:
    por_grupo = {g: [p for p in CATALOG.values() if p.group == g] for g in TEMAS}
    assert [len(v) for v in por_grupo.values()] == [4, 4, 4, 1]
    assert sum(p.n_csv for p in por_grupo["bolsistas-uab"]) == 13
    assert sum(p.n_csv for p in por_grupo["ofertas-uab"]) == 13
    assert sum(p.n_csv for p in por_grupo["contratos"]) == 5
    assert sum(p.n_csv for p in por_grupo["licitacoes"]) == 2
    # os temas saíram dos grupos de domínio: nenhum pacote em dois lugares
    for group in ("fomento", "gestao", "bolsas"):
        assert not {p.tema for p in CATALOG.values() if p.group == group} & set(
            TEMAS.values()
        )


def test_bolsistas_uab_todas_as_eras_numa_consulta(ckan: FakeCkan) -> None:
    entries = list_datasets("bolsistas-uab")
    # 13 CSV publicados menos o do ProEB: 12 entradas, uma por ano-base
    assert [e["id"] for e in entries] == [
        f"bolsistas-uab_{ano}" for ano in (*range(2013, 2025),)
    ]
    assert {e["group"] for e in entries} == {"bolsistas-uab"}
    assert {e["base_id"] for e in entries} == {"bolsistas-uab"}
    assert {e["ext"] for e in entries} == {"csv"}
    assert [e["year"] for e in entries] == list(range(2013, 2025))
    # uma só chamada ao CKAN para o tema inteiro
    assert len(ckan.requests) == 1
    assert ckan.requests[0].url.params["fq"] == f"groups:{TEMA_UAB}"


def test_ofertas_uab_todas_as_eras_numa_consulta(ckan: FakeCkan) -> None:
    entries = list_datasets("ofertas-uab")
    # 13 CSV publicados, um por ano de início da oferta; o nome do arquivo e o do
    # recurso mudam entre as eras, o ano é sempre o primeiro do nome do recurso
    assert [e["id"] for e in entries] == [
        f"ofertas-uab_{ano}" for ano in range(2013, 2026)
    ]
    assert {e["group"] for e in entries} == {"ofertas-uab"}
    assert {e["ext"] for e in entries} == {"csv"}
    assert len(ckan.requests) == 1
    assert ckan.requests[0].url.params["fq"] == f"groups:{TEMA_OFERTAS}"


def test_ofertas_uab_nao_se_mistura_com_bolsistas_uab(ckan: FakeCkan) -> None:
    ofertas = {e["url"] for e in list_datasets("ofertas-uab")}
    bolsistas = {e["url"] for e in list_datasets("bolsistas-uab")}
    assert ofertas and not ofertas & bolsistas
    assert all("programa-uab" in u or "dados-uab" in u for u in ofertas)


def test_ofertas_uab_caminho_do_bruto(ckan: FakeCkan, tmp_path: Path) -> None:
    entries = list_datasets("ofertas-uab")
    caminhos = {
        e["year"]: path_builder(tmp_path, e, None).relative_to(tmp_path).as_posix()
        for e in entries
    }
    assert caminhos[2013] == "ofertas-uab/ofertas-uab_2013@20190923.csv"
    assert caminhos[2025] == "ofertas-uab/ofertas-uab_2025@20261116.csv"


def test_ofertas_uab_era_nova_entra_sem_mudar_o_catalogo(ckan: FakeCkan) -> None:
    ckan.temas[TEMA_OFERTAS].insert(
        0,
        _package(
            "2026-a-2028-programa-universidade-aberta-do-brasil-uab",
            _csv_xlsx(
                "BR-CAPES-PROGRAMA-UAB-2026-2027-10-01",
                "br-capes-programa-uab-2026-2027-10-01",
                "2027-10-20T10:00:00",
            ),
        ),
    )
    assert list_datasets("ofertas-uab")[-1]["id"] == "ofertas-uab_2026"


def test_recurso_de_outro_conjunto_fica_fora_e_diz_onde_e_coletado(
    ckan: FakeCkan, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="capes_fetcher.catalog"):
        entries = list_datasets("bolsistas-uab")
    assert not any("proeb" in e["url"] for e in entries)
    assert 2025 not in {e["year"] for e in entries}
    # o arquivo é do bolsistas-proeb: o aviso diz onde ele é coletado, sem alarme
    avisos = [r for r in caplog.records if "ProEB" in r.getMessage()]
    assert avisos
    assert all(r.levelno == logging.INFO for r in avisos)
    assert all("coletado em bolsistas-proeb" in r.getMessage() for r in avisos)


def test_era_nova_entra_sem_mudar_o_catalogo(ckan: FakeCkan, tmp_path: Path) -> None:
    """Virada de ano: o pacote de 2026 aparece no tema e entra na coleta."""
    ckan.temas[TEMA_UAB].insert(
        0,
        _package(
            "2026-a-2028-bolsistas-da-universidade-aberta-do-brasil-uab",
            _csv_xlsx(
                "BR-CAPES-BOLSISTAS-UAB-2026-2027-03-01",
                "br-capes-bolsistas-uab-2026-2027-03-01",
                "2027-03-02T10:00:00",
            ),
        ),
    )
    assert "2026-a-2028-bolsistas-da-universidade-aberta-do-brasil-uab" not in CATALOG
    entries = list_datasets("bolsistas-uab")
    assert entries[-1]["id"] == "bolsistas-uab_2026"
    assert entries[-1]["year"] == 2026
    # as eras antigas seguem com o mesmo caminho no bruto
    antigo = next(e for e in entries if e["id"] == "bolsistas-uab_2024")
    caminho = path_builder(tmp_path, antigo, None).relative_to(tmp_path)
    assert caminho.as_posix() == "bolsistas-uab/bolsistas-uab_2024@20251001.csv"


def test_contratos_o_ano_do_arquivo_e_o_primeiro_do_periodo(ckan: FakeCkan) -> None:
    entries = list_datasets("contratos")
    assert [e["id"] for e in entries] == [
        "contratos_2017",
        "contratos_2023",
        "contratos_2025",
    ]
    assert [e["group"] for e in entries] == ["contratos"] * 3
    # o nome do recurso, não o do arquivo, dá o ano ("levantamento-...-2025-2026")
    assert entries[2]["name"] == "BR-CAPES-CONTRATOS-2025A2026-2026-10-01"


def test_licitacoes_duas_edicoes(ckan: FakeCkan) -> None:
    entries = list_datasets("licitacoes")
    assert [e["id"] for e in entries] == ["licitacoes_2023", "licitacoes_2025"]


def test_caminho_do_bruto_segue_pasta_ano_e_carimbo(
    ckan: FakeCkan, tmp_path: Path
) -> None:
    contratos = list_datasets("contratos")
    caminhos = [
        path_builder(tmp_path, e, None).relative_to(tmp_path).as_posix()
        for e in contratos
    ]
    assert caminhos == [
        "contratos/contratos_2017@20210519.csv",
        "contratos/contratos_2023@20251007.csv",
        "contratos/contratos_2025@20261026.csv",
    ]
    # o carimbo é a data real do arquivo quando o HEAD a traz
    assert path_builder(tmp_path, contratos[0], dt.date(2021, 6, 1)).name == (
        "contratos_2017@20210601.csv"
    )


def test_tema_sem_pacote_e_erro_nunca_coleta_vazia(ckan: FakeCkan) -> None:
    ckan.temas[TEMA_LICITACOES] = []
    with pytest.raises(CkanError, match=TEMA_LICITACOES):
        list_datasets("licitacoes")
    assert "licitacoes" not in catalog._CACHE


def test_pacote_do_catalogo_que_saiu_do_tema_avisa_e_segue(
    ckan: FakeCkan, caplog: pytest.LogCaptureFixture
) -> None:
    ckan.temas[TEMA_CONTRATOS] = ckan.temas[TEMA_CONTRATOS][:1]
    with caplog.at_level(logging.WARNING, logger="capes_fetcher.catalog"):
        entries = list_datasets("contratos")
    assert [e["id"] for e in entries] == ["contratos_2023", "contratos_2025"]
    ausentes = [
        r.getMessage() for r in caplog.records if "não está mais" in r.getMessage()
    ]
    assert any("2017-a-2020-contratos-realizados-pela-capes" in m for m in ausentes)


def test_resultado_e_guardado_em_cache_por_processo(ckan: FakeCkan) -> None:
    list_datasets("licitacoes")
    list_datasets("licitacoes")
    assert len(ckan.requests) == 1


def test_macro_aliases_incluem_os_conjuntos() -> None:
    from capes_fetcher.catalog import expand_group

    assert {"bolsistas-uab", "ofertas-uab"} <= set(expand_group("bolsas-e-fomento"))
    assert expand_group("uab") == ["bolsistas-uab", "ofertas-uab"]
    assert {"contratos", "licitacoes"} <= set(expand_group("institucional"))
    # os grupos de domínio seguem só com pacotes listados
    for group in ("fomento", "gestao", "bolsas"):
        assert {r["tier"] for r in catalog_rows(group)} == {"listed"}


def test_download_simulado_grava_no_caminho_do_bruto(
    ckan: FakeCkan, tmp_path: Path
) -> None:
    entry = next(e for e in list_datasets("licitacoes") if e["year"] == 2025)
    destino = path_builder(tmp_path, entry, dt.date(2026, 10, 26))
    cliente = catalog.CapesClient()
    baixado = cliente.download_resource(
        entry["url"], destino, dataset_id=entry["group"]
    )
    assert baixado == destino
    assert destino.parent.name == "licitacoes"
    assert destino.name == "licitacoes_2025@20261026.csv"
    assert destino.read_text(encoding="utf-8").startswith("coluna_a;coluna_b")
    manifesto = json.loads(
        destino.with_name(destino.name + ".manifest.json").read_text(encoding="utf-8")
    )
    assert manifesto["dataset_id"] == "licitacoes"


# --- bolsistas-proeb: recurso apontado num pacote de outro tema -------------------


def test_origem_declarada_no_catalogo() -> None:
    assert ORIGENS == {"bolsistas-proeb": (PACOTE_PROEB, "proeb")}
    [linha] = catalog_rows("bolsistas-proeb")
    assert (linha["group"], linha["slug"], linha["tier"]) == (
        "bolsistas-proeb",
        PACOTE_PROEB,
        "r1",
    )
    # o pacote é o da UAB: o catálogo não ganha um pacote a mais, nem lista o recurso
    # no grupo de bolsistas-uab
    assert CATALOG[PACOTE_PROEB].group == "bolsistas-uab"
    assert [r["group"] for r in catalog_rows("bolsistas-uab")] == ["bolsistas-uab"] * 4


def test_proeb_um_arquivo_do_pacote_de_outro_tema(ckan: FakeCkan) -> None:
    entries = list_datasets("bolsistas-proeb")
    assert [e["id"] for e in entries] == ["bolsistas-proeb_2025"]
    [entry] = entries
    assert (entry["group"], entry["base_id"], entry["year"], entry["ext"]) == (
        "bolsistas-proeb",
        "bolsistas-proeb",
        2025,
        "csv",
    )
    assert entry["url"].endswith("/br-capes-bolsas-proeb-2025-2026-10-01.csv")
    # um package_show do pacote hospedeiro, nenhuma consulta ao tema
    assert [r.url.path.rsplit("/", 1)[-1] for r in ckan.requests] == ["package_show"]
    assert ckan.requests[0].url.params["id"] == PACOTE_PROEB


def test_proeb_e_uab_dividem_o_pacote_sem_se_misturar(ckan: FakeCkan) -> None:
    proeb = {e["url"] for e in list_datasets("bolsistas-proeb")}
    uab = {e["url"] for e in list_datasets("bolsistas-uab")}
    assert proeb and not proeb & uab


def test_proeb_caminho_do_bruto(ckan: FakeCkan, tmp_path: Path) -> None:
    [entry] = list_datasets("bolsistas-proeb")
    caminho = path_builder(tmp_path, entry, None).relative_to(tmp_path)
    assert caminho.as_posix() == "bolsistas-proeb/bolsistas-proeb_2025@20261112.csv"


def test_proeb_arquivo_que_saiu_do_pacote_e_erro_com_a_causa(ckan: FakeCkan) -> None:
    """A CAPES corrigiu o pacote (o arquivo da UAB no lugar): nada de coleta vazia."""
    pacote = next(p for p in ckan.temas[TEMA_UAB] if p["name"] == PACOTE_PROEB)
    pacote["resources"] = [r for r in pacote["resources"] if "proeb" not in r["url"]]
    with pytest.raises(CkanError, match="proeb.*discover"):
        list_datasets("bolsistas-proeb")
    assert "bolsistas-proeb" not in catalog._CACHE
    # o bolsistas-uab, esse, segue sem o arquivo do ProEB
    assert all("proeb" not in e["url"] for e in list_datasets("bolsistas-uab"))


def test_proeb_pacote_que_sumiu_e_erro(ckan: FakeCkan) -> None:
    ckan.temas[TEMA_UAB] = [
        p for p in ckan.temas[TEMA_UAB] if p["name"] != PACOTE_PROEB
    ]
    with pytest.raises(CkanError):
        list_datasets("bolsistas-proeb")
    assert "bolsistas-proeb" not in catalog._CACHE


def test_proeb_ano_novo_no_mesmo_pacote_entra_sozinho(ckan: FakeCkan) -> None:
    """Um segundo arquivo do ProEB no pacote vira outra entrada, sem mudar o código."""
    pacote = next(p for p in ckan.temas[TEMA_UAB] if p["name"] == PACOTE_PROEB)
    pacote["resources"] += _csv_xlsx(
        "BR-CAPES-BOLSISTAS-UAB-2026-2027-10-01",
        "br-capes-bolsas-proeb-2026-2027-10-01",
        "2027-11-12T10:00:00",
    )
    assert [e["id"] for e in list_datasets("bolsistas-proeb")] == [
        "bolsistas-proeb_2025",
        "bolsistas-proeb_2026",
    ]


def test_alias_de_bolsas_inclui_o_proeb() -> None:
    from capes_fetcher.catalog import expand_group

    assert "bolsistas-proeb" in expand_group("bolsas-e-fomento")


def test_proeb_reaproveita_o_pacote_que_a_busca_do_tema_ja_trouxe(
    ckan: FakeCkan,
) -> None:
    """Listados na mesma rodada, o ProEB não pede o pacote hospedeiro de novo."""
    list_datasets("bolsistas-uab")
    [entry] = list_datasets("bolsistas-proeb")
    assert entry["id"] == "bolsistas-proeb_2025"
    assert [r.url.path.rsplit("/", 1)[-1] for r in ckan.requests] == ["package_search"]


def test_proeb_sozinho_pede_o_pacote_hospedeiro(ckan: FakeCkan) -> None:
    """Sem a busca do tema na rodada, um ``package_show`` basta."""
    list_datasets("bolsistas-proeb")
    assert [r.url.path.rsplit("/", 1)[-1] for r in ckan.requests] == ["package_show"]


def test_recursos_de_mesmo_nome_cada_dataset_recebe_o_seu(ckan: FakeCkan) -> None:
    """O arquivo do ProEB e o da UAB 2025 com o mesmo ``name``: nenhum se perde."""
    pacote = next(p for p in ckan.temas[TEMA_UAB] if p["name"] == PACOTE_PROEB)
    nome = "BR-CAPES-BOLSISTAS-2025-2026-10-01"
    pacote["resources"] += [
        _resource(
            "CSV", nome, "br-capes-bolsistas-uab-2025-2026-10-01.csv", "2026-11-01"
        ),
        _resource(
            "CSV", nome, "br-capes-bolsas-proeb-2025-2026-10-01.csv", "2026-11-12"
        ),
    ]
    pacote["resources"] = [
        r
        for r in pacote["resources"]
        if r["name"] == nome or "2025-2026" not in r["url"]
    ]
    uab = {e["url"].rsplit("/", 1)[-1] for e in list_datasets("bolsistas-uab")}
    proeb = {e["url"].rsplit("/", 1)[-1] for e in list_datasets("bolsistas-proeb")}
    assert "br-capes-bolsistas-uab-2025-2026-10-01.csv" in uab
    assert proeb == {"br-capes-bolsas-proeb-2025-2026-10-01.csv"}
