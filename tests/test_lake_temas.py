"""Conversão de bolsistas da UAB, contratos e licitações: eras e virada de ano.

Todos os dados são sintéticos: nomes ``PESSOA FICTICIA N``, CPF com a máscara da fonte
e zeros nos dígitos, instituições e empresas inventadas.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")

import polars as pl  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from test_lake_tipado import (  # noqa: E402
    BOLSISTAS_2013,
    BOLSISTAS_2017,
    BOLSISTAS_2021,
    BOLSISTAS_2024,
    _parquets,
)

from capes_fetcher.lake import SOURCE_ID, converter  # noqa: E402


def _linha(header: list[str], **valores: str) -> str:
    return ";".join(valores.get(h, "") for h in header)


def _bolsista(header: list[str], n: int, **over: str) -> str:
    base = {
        "NM_BOLSISTA": f"PESSOA FICTICIA {n}",
        "CPF_BOLSISTA": "***.000.000-**",
        "NR_CPF_BOLSISTA": "***.000.000-**",
        "NR_DOCUMENTO_BOLSISTA": "***.000.000-**",
        "NM_ENTIDADE_ENSINO": "UNIVERSIDADE FICTICIA DO EXEMPLO",
        "SG_ENTIDADE_ENSINO": "UFIC",
        "SG_DIRETORIA": "DED",
        "SG_SISTEMA_ORIGEM": "SGB",
        "CD_MODALIDADE_SGB": "6",
        "DS_MODALIDADE_PAGAMENTO": "TUTOR A DISTÂNCIA",
        "CD_MOEDA": "R$",
        "VL_BOLSISTA_PAGAMENTO": "1100",
        "ME_REFERENCIA": "01",
        "AN_REFERENCIA": "2024",
        "AN_INICIO_BOLSA": "2022",
        **over,
    }
    return _linha(header, **base)


def _gravar(
    raiz: Path, dataset: str, nome: str, linhas: list[str], codec: str = "utf-8"
) -> Path:
    caminho = raiz / dataset / nome
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(("\n".join(linhas) + "\n").encode(codec))
    return caminho


def _ler(lake: Path, dataset: str) -> pl.DataFrame:
    partes = [
        pl.read_parquet(p).with_columns(
            ano=pl.lit(int(p.parent.name.removeprefix("ano=")), dtype=pl.Int32)
        )
        for p in _parquets(lake, dataset)
    ]
    return pl.concat(partes, how="diagonal_relaxed")


# --- bolsistas da UAB -----------------------------------------------------------------


def test_bolsistas_virada_de_ano_uma_particao_por_ano_de_referencia(
    tmp_path: Path,
) -> None:
    """Um arquivo com dezembro e janeiro grava um Parquet em cada ``ano=``."""
    h = BOLSISTAS_2024
    linhas = [
        ";".join(h),
        _bolsista(h, 1, AN_REFERENCIA="2024", ME_REFERENCIA="12"),
        _bolsista(h, 2, AN_REFERENCIA="2025", ME_REFERENCIA="01"),
        _bolsista(h, 3, AN_REFERENCIA="2025", ME_REFERENCIA="02"),
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2024@20260101.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "bolsistas-uab"
    assert sorted(p.name for p in base.glob("ano=*")) == ["ano=2024", "ano=2025"]
    assert pq.read_table(next((base / "ano=2025").glob("*.parquet"))).num_rows == 2
    assert check_dataset(base) == []


def test_bolsistas_eras_diferentes_no_mesmo_dataset(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    casos = [
        ("bolsistas-uab_2013@20211210.csv", BOLSISTAS_2013, "2013", "03"),
        ("bolsistas-uab_2017@20211020.csv", BOLSISTAS_2017, "2017", "12"),
        ("bolsistas-uab_2021@20230706.csv", BOLSISTAS_2021, "2021", "3"),
        ("bolsistas-uab_2024@20251001.csv", BOLSISTAS_2024, "2024", "11"),
    ]
    for nome, header, ano, mes in casos:
        _gravar(
            raw,
            "bolsistas-uab",
            nome,
            [
                ";".join(header),
                _bolsista(header, 1, AN_REFERENCIA=ano, ME_REFERENCIA=mes),
            ],
        )

    res = converter.convert(raw, tmp_path / "lake")

    assert (res.converted, res.skipped, res.errors) == (4, 0, [])
    dados = _ler(tmp_path / "lake", "bolsistas-uab").sort("ano")
    assert dados["ano"].to_list() == [2013, 2017, 2021, 2024]
    assert dados["mes"].to_list() == [3, 12, 3, 11]
    # o CPF tem três cabeçalhos, uma só coluna
    assert dados["cpf_bolsista"].to_list() == ["***.000.000-**"] * 4
    # coluna de outra era vem nula na leitura com união por nome
    assert dados["sigla_ies"].to_list() == [None, "UFIC", "UFIC", "UFIC"]
    assert dados["ano_inicio_bolsa"].null_count() == 3
    assert dados["valor_pagamento"].dtype == pl.Decimal(18, 2)
    assert dados["valor_pagamento"].to_list() == [Decimal("1100.00")] * 4


def test_bolsistas_arquivo_em_windows_1252(tmp_path: Path) -> None:
    h = BOLSISTAS_2017
    linhas = [
        ";".join(h),
        _bolsista(
            h, 1, AN_REFERENCIA="2017", DS_MODALIDADE_PAGAMENTO="ASSISTENTE À DOCÊNCIA"
        ),
    ]
    _gravar(
        tmp_path / "raw",
        "bolsistas-uab",
        "bolsistas-uab_2017@20211020.csv",
        linhas,
        "cp1252",
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "bolsistas-uab")
    assert dados["modalidade_pagamento"].to_list() == ["ASSISTENTE À DOCÊNCIA"]


def test_bolsistas_valor_que_nao_e_numero_derruba_o_arquivo(tmp_path: Path) -> None:
    h = BOLSISTAS_2017
    linhas = [
        ";".join(h),
        _bolsista(h, 1, AN_REFERENCIA="2017", VL_BOLSISTA_PAGAMENTO="mil"),
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2017@20211020.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "valor_pagamento" in res.errors[0]
    assert "mil" in res.errors[0]


def test_bolsistas_segunda_rodada_pula_o_que_esta_em_dia(tmp_path: Path) -> None:
    h = BOLSISTAS_2017
    linhas = [";".join(h), _bolsista(h, 1, AN_REFERENCIA="2017")]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2017@20211020.csv", linhas
    )

    primeira = converter.convert(tmp_path / "raw", tmp_path / "lake")
    segunda = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert (primeira.converted, segunda.converted, segunda.skipped) == (1, 0, 1)


def test_bolsistas_versao_nova_do_arquivo_substitui_a_antiga(tmp_path: Path) -> None:
    """O carimbo mais recente vence: a republicação do mesmo ano não duplica linhas."""
    h = BOLSISTAS_2017
    raw = tmp_path / "raw"
    _gravar(
        raw,
        "bolsistas-uab",
        "bolsistas-uab_2017@20211020.csv",
        [";".join(h), _bolsista(h, 1, AN_REFERENCIA="2017")],
    )
    _gravar(
        raw,
        "bolsistas-uab",
        "bolsistas-uab_2017@20211201.csv",
        [
            ";".join(h),
            _bolsista(h, 1, AN_REFERENCIA="2017"),
            _bolsista(h, 2, AN_REFERENCIA="2017"),
        ],
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert res.errors == []
    assert _ler(tmp_path / "lake", "bolsistas-uab").height == 2


def test_inventario_declara_o_dataset_da_pasta(tmp_path: Path) -> None:
    h = BOLSISTAS_2017
    caminho = _gravar(
        tmp_path / "raw",
        "bolsistas-uab",
        "bolsistas-uab_2017@20211020.csv",
        [";".join(h), _bolsista(h, 1, AN_REFERENCIA="2017")],
    )

    [plano] = converter.inventory(tmp_path / "raw")

    assert plano.path == caminho
    assert (plano.dataset, plano.skip_reason) == ("bolsistas-uab", None)
    assert "bolsistas-uab" in converter.datasets()
