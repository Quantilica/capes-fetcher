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
    BOLSISTAS_PROEB,
    OFERTAS_2013,
    OFERTAS_2017,
    OFERTAS_2024,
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


def test_bolsistas_programa_uab_converte(tmp_path: Path) -> None:
    h = BOLSISTAS_2024
    linhas = [
        ";".join(h),
        _bolsista(h, 1, SG_PROGRAMA="UAB"),
        _bolsista(h, 2, SG_PROGRAMA=" uab "),
        _bolsista(h, 3, SG_PROGRAMA=""),
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2024@20251001.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert (res.converted, res.errors) == (1, [])


def test_bolsistas_arquivo_do_proeb_com_nome_de_bolsistas_uab_e_recusado(
    tmp_path: Path,
) -> None:
    """O CSV do ProEB que a fonte põe no pacote da UAB não vira dado da UAB."""
    linhas = [";".join(BOLSISTAS_PROEB)] + [
        _proeb(n, SG_PROGRAMA="PROFEXEMPLO") for n in (1, 2)
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2025@20261112.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    [erro] = res.errors
    assert "SG_PROGRAMA" in erro and "PROFEXEMPLO" in erro
    assert "bolsistas-uab" in erro and "outro dataset" in erro
    assert _parquets(tmp_path / "lake", "bolsistas-uab") == []


def test_bolsistas_arquivo_com_um_programa_de_fora_no_meio_e_recusado(
    tmp_path: Path,
) -> None:
    h = BOLSISTAS_2024
    linhas = [
        ";".join(h),
        _bolsista(h, 1, SG_PROGRAMA="UAB"),
        _bolsista(h, 2, SG_PROGRAMA="PROFMAT"),
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-uab", "bolsistas-uab_2024@20251001.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0 and len(res.errors) == 1
    assert "PROFMAT" in res.errors[0]


def test_proeb_arquivo_da_uab_com_nome_de_proeb_e_recusado(tmp_path: Path) -> None:
    linhas = [";".join(BOLSISTAS_PROEB), _proeb(1, SG_PROGRAMA="UAB")]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    [erro] = res.errors
    assert "UAB" in erro and "bolsistas-proeb" in erro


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


# --- bolsistas do ProEB ---------------------------------------------------------------


def _proeb(n: int, **over: str) -> str:
    base = {
        "SG_PROGRAMA": "PROFEXEMPLO",
        "NM_ENTIDADE_ENSINO": "UNIVERSIDADE FICTICIA DO EXEMPLO",
        "SG_ENTIDADE_ENSINO": "UFIC",
        "NM_BOLSISTA": f"PESSOA FICTICIA {n}",
        "NR_DOCUMENTO_BOLSISTA": "***.000.000-**",
        "NM_NIVEL": "MESTRADO PROFISSIONAL",
        "AN_REFERENCIA": "2025",
        "ME_REFERENCIA": "01",
        "AN_INICIO_BOLSA": "2024",
        "ME_INICIO_BOLSA": "03",
        "AN_FIM_BOLSA": "2026",
        "ME_FIM_BOLSA": "02",
        "VL_BOLSISTA_PAGAMENTO": "2100.0000",
        **over,
    }
    return _linha(BOLSISTAS_PROEB, **base)


def test_proeb_um_ano_doze_meses_uma_particao(tmp_path: Path) -> None:
    linhas = [";".join(BOLSISTAS_PROEB)] + [
        _proeb(n, ME_REFERENCIA=f"{n:02d}") for n in range(1, 13)
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert (res.converted, res.skipped, res.errors) == (1, 0, [])
    base = tmp_path / "lake" / SOURCE_ID / "bolsistas-proeb"
    assert [p.name for p in base.glob("ano=*")] == ["ano=2025"]
    dados = _ler(tmp_path / "lake", "bolsistas-proeb")
    assert dados["mes"].to_list() == list(range(1, 13))
    assert dados["valor_pagamento"].dtype == pl.Decimal(18, 2)
    assert dados["valor_pagamento"].to_list() == [Decimal("2100.00")] * 12
    assert dados["cpf_bolsista"].to_list() == ["***.000.000-**"] * 12
    assert check_dataset(base) == []


def test_proeb_virada_de_ano_uma_particao_por_ano_de_referencia(
    tmp_path: Path,
) -> None:
    """Uma edição que traga dezembro e janeiro grava um Parquet em cada ``ano=``."""
    linhas = [
        ";".join(BOLSISTAS_PROEB),
        _proeb(1, AN_REFERENCIA="2025", ME_REFERENCIA="12"),
        _proeb(2, AN_REFERENCIA="2026", ME_REFERENCIA="01"),
    ]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "bolsistas-proeb"
    assert sorted(p.name for p in base.glob("ano=*")) == ["ano=2025", "ano=2026"]


def test_proeb_arquivo_em_windows_1252(tmp_path: Path) -> None:
    linhas = [
        ";".join(BOLSISTAS_PROEB),
        _proeb(1, NM_ENTIDADE_ENSINO="UNIVERSIDADE FICTICIA DA PARAÍBA"),
    ]
    _gravar(
        tmp_path / "raw",
        "bolsistas-proeb",
        "bolsistas-proeb_2025@20261012.csv",
        linhas,
        "cp1252",
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "bolsistas-proeb")
    assert dados["nome_ies"].to_list() == ["UNIVERSIDADE FICTICIA DA PARAÍBA"]


def test_proeb_valor_que_nao_e_numero_derruba_o_arquivo(tmp_path: Path) -> None:
    linhas = [";".join(BOLSISTAS_PROEB), _proeb(1, VL_BOLSISTA_PAGAMENTO="dois mil")]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "valor_pagamento" in res.errors[0]


def test_proeb_coluna_nova_da_fonte_derruba_o_arquivo_com_o_nome(
    tmp_path: Path,
) -> None:
    """Uma coluna que o contrato não declara não é gravada em silêncio."""
    cabecalho = [*BOLSISTAS_PROEB, "SG_UF"]
    linhas = [";".join(cabecalho), _proeb(1) + ";ZZ"]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "SG_UF" in res.errors[0]


def test_proeb_e_uab_nao_se_misturam_no_lake(tmp_path: Path) -> None:
    """Cada pasta do bruto é um dataset: o ProEB não entra em ``bolsistas-uab``."""
    raw = tmp_path / "raw"
    _gravar(
        raw,
        "bolsistas-proeb",
        "bolsistas-proeb_2025@20261012.csv",
        [";".join(BOLSISTAS_PROEB), _proeb(1)],
    )
    _gravar(
        raw,
        "bolsistas-uab",
        "bolsistas-uab_2024@20251001.csv",
        [";".join(BOLSISTAS_2024), _bolsista(BOLSISTAS_2024, 2, AN_REFERENCIA="2024")],
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert (res.converted, res.errors) == (2, [])
    proeb = _ler(tmp_path / "lake", "bolsistas-proeb")
    uab = _ler(tmp_path / "lake", "bolsistas-uab")
    assert proeb["nome_bolsista"].to_list() == ["PESSOA FICTICIA 1"]
    assert uab["nome_bolsista"].to_list() == ["PESSOA FICTICIA 2"]


def test_proeb_segunda_rodada_pula_o_que_esta_em_dia(tmp_path: Path) -> None:
    linhas = [";".join(BOLSISTAS_PROEB), _proeb(1)]
    _gravar(
        tmp_path / "raw", "bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv", linhas
    )

    primeira = converter.convert(tmp_path / "raw", tmp_path / "lake")
    segunda = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert (primeira.converted, segunda.converted, segunda.skipped) == (1, 0, 1)


def test_proeb_inventario_declara_o_dataset_da_pasta(tmp_path: Path) -> None:
    caminho = _gravar(
        tmp_path / "raw",
        "bolsistas-proeb",
        "bolsistas-proeb_2025@20261012.csv",
        [";".join(BOLSISTAS_PROEB), _proeb(1)],
    )

    [plano] = converter.inventory(tmp_path / "raw")

    assert plano.path == caminho
    assert (plano.dataset, plano.skip_reason) == ("bolsistas-proeb", None)
    assert "bolsistas-proeb" in converter.datasets()


# --- ofertas de cursos da UAB ---------------------------------------------------------


def _oferta(header: list[str], **over: str) -> str:
    base = {
        "AN_INICIO_OFERTA": "2024",
        "NM_REGIAO": "Sul",
        "SG_UF": "ZZ",
        "SG_INSTITUICAO_ENSINO": "UFIC",
        "NM_IES": "UNIVERSIDADE FICTICIA DO EXEMPLO",
        "DS_TIPO_CURSO": "Licenciatura",
        "NM_CURSO": "PEDAGOGIA FICTICIA",
        "ST_FORMACAO_PROFESSORES": "S",
        "NM_SITUACAO_OFERTA": "Ativa",
        "ID_POLO": "7",
        "NM_POLO": "CIDADE FICTICIA-ZZ CENTRO",
        "QT_CADASTRADOS": "10",
        "QT_INGRESSANTES": "10",
        "QT_FORMADO": "4",
        **over,
    }
    return _linha(header, **base)


def _gravar_oferta(
    raiz: Path,
    nome: str,
    header: list[str],
    linhas: list[str],
    *,
    sep: str = ";",
    codec: str = "utf-8",
) -> Path:
    corpo = [sep.join(header), *(linha.replace(";", sep) for linha in linhas)]
    return _gravar(raiz, "ofertas-uab", nome, corpo, codec)


def test_ofertas_cada_era_com_o_seu_separador_no_mesmo_dataset(tmp_path: Path) -> None:
    """2013 a 2020 vêm separados por vírgula; de 2021 em diante, por ponto e vírgula."""
    raw = tmp_path / "raw"
    _gravar_oferta(
        raw,
        "ofertas-uab_2013@20190923.csv",
        OFERTAS_2013,
        [_oferta(OFERTAS_2013, AN_INICIO_OFERTA="2013", QT_CURSANDO="1")],
        sep=",",
        codec="cp1252",
    )
    _gravar_oferta(
        raw,
        "ofertas-uab_2017@20210514.csv",
        OFERTAS_2017,
        [_oferta(OFERTAS_2017, AN_INICIO_OFERTA="2017", ST_FORMACAO_PROFESSORES="SIM")],
        sep=",",
    )
    _gravar_oferta(
        raw,
        "ofertas-uab_2021@20230707.csv",
        OFERTAS_2017,
        [_oferta(OFERTAS_2017, AN_INICIO_OFERTA="2021", ST_FORMACAO_PROFESSORES="NÃO")],
    )
    _gravar_oferta(
        raw,
        "ofertas-uab_2024@20251016.csv",
        OFERTAS_2024,
        [_oferta(OFERTAS_2024, DS_EMAIL_POLO="polo@exemplo.invalid")],
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert (res.converted, res.skipped, res.errors) == (4, 0, [])
    dados = _ler(tmp_path / "lake", "ofertas-uab").sort("ano")
    assert dados["ano"].to_list() == [2013, 2017, 2021, 2024]
    assert dados["ano_inicio_oferta"].to_list() == [2013, 2017, 2021, 2024]
    # o código do polo é texto: 7 continua 7, sem virar número em lugar nenhum
    assert dados["codigo_polo"].to_list() == ["7"] * 4
    # SIM, NÃO, S: o mesmo lógico; a era sem a coluna vem nula
    assert dados["formacao_professores"].to_list() == [None, True, False, True]
    # contagens com o cabeçalho de cada era: uma coluna por conceito
    assert dados["quantidade_formados"].to_list() == [4, 4, 4, None]
    assert dados["quantidade_cadastrados"].to_list() == [10, 10, 10, None]
    assert dados["quantidade_ingressantes"].to_list() == [None, None, None, 10]
    assert dados["email_polo"].to_list() == [None, None, None, "polo@exemplo.invalid"]
    assert dados["quantidade_cursando"].dtype == pl.Int64


def test_ofertas_contagem_vazia_e_nula_nao_zero(tmp_path: Path) -> None:
    """A fonte deixa a contagem vazia nas ofertas sem apuração: nulo, não 0."""
    h = OFERTAS_2024
    linhas = [
        _oferta(h, QT_INGRESSANTES="", QT_FORMADOS="", NM_SITUACAO_OFERTA="Cancelada"),
        _oferta(h, QT_INGRESSANTES="0", QT_FORMADOS="0"),
    ]
    _gravar_oferta(tmp_path / "raw", "ofertas-uab_2024@20251016.csv", h, linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "ofertas-uab")
    assert dados["quantidade_ingressantes"].to_list() == [None, 0]
    assert dados["quantidade_formados"].to_list() == [None, 0]


def test_ofertas_a_particao_e_o_ano_de_inicio_da_oferta_de_cada_linha(
    tmp_path: Path,
) -> None:
    h = OFERTAS_2024
    linhas = [
        _oferta(h, AN_INICIO_OFERTA="2023"),
        _oferta(h, AN_INICIO_OFERTA="2024"),
        _oferta(h, AN_INICIO_OFERTA="2024"),
    ]
    _gravar_oferta(tmp_path / "raw", "ofertas-uab_2024@20251016.csv", h, linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "ofertas-uab"
    assert sorted(p.name for p in base.glob("ano=*")) == ["ano=2023", "ano=2024"]
    assert check_dataset(base) == []


def test_ofertas_contagem_que_nao_e_inteiro_derruba_o_arquivo(tmp_path: Path) -> None:
    h = OFERTAS_2024
    _gravar_oferta(
        tmp_path / "raw",
        "ofertas-uab_2024@20251016.csv",
        h,
        [_oferta(h, QT_FORMADOS="muitos")],
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "quantidade_formados" in res.errors[0]


def test_ofertas_formacao_de_professores_desconhecida_derruba_o_arquivo(
    tmp_path: Path,
) -> None:
    """Um valor novo da fonte (nem SIM/S nem NÃO/N) não vira lógico em silêncio."""
    h = OFERTAS_2024
    _gravar_oferta(
        tmp_path / "raw",
        "ofertas-uab_2024@20251016.csv",
        h,
        [_oferta(h, ST_FORMACAO_PROFESSORES="TALVEZ")],
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "formacao_professores" in res.errors[0]


def test_ofertas_coluna_nova_da_fonte_derruba_o_arquivo_com_o_nome(
    tmp_path: Path,
) -> None:
    h = [*OFERTAS_2024, "QT_COLUNA_NOVA"]
    _gravar_oferta(
        tmp_path / "raw",
        "ofertas-uab_2024@20251016.csv",
        h,
        [_oferta(h, QT_COLUNA_NOVA="1")],
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "QT_COLUNA_NOVA" in res.errors[0]


def test_ofertas_segunda_rodada_pula_e_versao_nova_substitui(tmp_path: Path) -> None:
    h = OFERTAS_2024
    raw = tmp_path / "raw"
    _gravar_oferta(raw, "ofertas-uab_2024@20251016.csv", h, [_oferta(h)])

    primeira = converter.convert(raw, tmp_path / "lake")
    segunda = converter.convert(raw, tmp_path / "lake")
    assert (primeira.converted, segunda.converted, segunda.skipped) == (1, 0, 1)

    # a CAPES republica o mesmo ano com uma linha a mais: o carimbo novo vence
    _gravar_oferta(
        raw, "ofertas-uab_2024@20261101.csv", h, [_oferta(h), _oferta(h, ID_POLO="8")]
    )
    terceira = converter.convert(raw, tmp_path / "lake")
    assert (terceira.converted, terceira.errors) == (1, [])
    assert _ler(tmp_path / "lake", "ofertas-uab").height == 2


def test_ofertas_inventario_declara_o_dataset_da_pasta(tmp_path: Path) -> None:
    h = OFERTAS_2024
    caminho = _gravar_oferta(
        tmp_path / "raw", "ofertas-uab_2024@20251016.csv", h, [_oferta(h)]
    )

    [plano] = converter.inventory(tmp_path / "raw")

    assert plano.path == caminho
    assert (plano.dataset, plano.skip_reason) == ("ofertas-uab", None)
    assert "ofertas-uab" in converter.datasets()


# --- contratos ------------------------------------------------------------------------

CONTRATOS_H = [
    "NR_CNPJ",
    "NM_EMPRESA",
    "NR_CONTRATO",
    "AN_INICIO_VIGENCIA",
    "AN_FIM_VIGENCIA",
    "AN_CONTRATO",
    "VL_CONTRATO",
    "TP_CONTRATO",
]


def _contrato(n: int, ano: str, valor: str, **over: str) -> str:
    base = {
        "NR_CNPJ": "00.000.000/0001-00",
        "NM_EMPRESA": f"EMPRESA FICTICIA {n} LTDA",
        "NR_CONTRATO": f"{n:02d}/{ano}",
        "AN_INICIO_VIGENCIA": "1/3/2025",
        "AN_FIM_VIGENCIA": " 01/03/2026",
        "AN_CONTRATO": ano,
        "VL_CONTRATO": valor,
        "TP_CONTRATO": "Administrativo",
        **over,
    }
    return _linha(CONTRATOS_H, **base)


def test_contratos_virada_de_ano_e_anos_antigos_no_mesmo_arquivo(
    tmp_path: Path,
) -> None:
    """A partição é o ano do contrato, não o do nome do arquivo."""
    linhas = [
        ";".join(CONTRATOS_H),
        _contrato(1, "2012", "100"),
        _contrato(2, "2013", "200"),
        _contrato(3, "2013", "300"),
    ]
    _gravar(tmp_path / "raw", "contratos", "contratos_2013@20180329.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "contratos"
    assert sorted(p.name for p in base.glob("ano=*")) == ["ano=2012", "ano=2013"]
    assert check_dataset(base) == []


def test_contratos_valor_em_tres_formas_na_mesma_coluna(tmp_path: Path) -> None:
    """``R$ 1.234,56``, ``R$ 1,234.56`` e ``$1,234.56`` vêm de edições e linhas
    diferentes e dão o mesmo número; o motor lê pela forma."""
    linhas = [
        ";".join(CONTRATOS_H),
        _contrato(1, "2025", " R$ 1.234,56"),
        _contrato(2, "2025", " R$ 1,234.56"),
        _contrato(3, "2025", "$1,234.56"),
        _contrato(4, "2025", "1234.56"),
        _contrato(5, "2025", "1234"),
    ]
    _gravar(tmp_path / "raw", "contratos", "contratos_2025@20261026.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    valores = _ler(tmp_path / "lake", "contratos")["valor_contrato"].to_list()
    assert valores == [Decimal("1234.56")] * 4 + [Decimal("1234.00")]


def test_contratos_datas_de_vigencia_ficam_como_a_fonte_publica(tmp_path: Path) -> None:
    """Dia e mês em ordem que muda de linha para linha: nada é convertido a data."""
    linhas = [
        ";".join(CONTRATOS_H),
        _contrato(1, "2018", "1", AN_INICIO_VIGENCIA="1/3/2018"),
        _contrato(2, "2018", "1", AN_INICIO_VIGENCIA="3/1/2018"),
        _contrato(3, "2018", "1", AN_INICIO_VIGENCIA="24/03/2018"),
        _contrato(4, "2018", "1", AN_INICIO_VIGENCIA="03/24/2018"),
        _contrato(5, "2018", "1", AN_INICIO_VIGENCIA="01JAN2018"),
        _contrato(6, "2018", "1", AN_INICIO_VIGENCIA="", AN_FIM_VIGENCIA=""),
    ]
    _gravar(tmp_path / "raw", "contratos", "contratos_2017@20210519.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "contratos")
    assert dados["inicio_vigencia"].to_list() == [
        "1/3/2018",
        "3/1/2018",
        "24/03/2018",
        "03/24/2018",
        "01JAN2018",
        None,
    ]
    assert dados["fim_vigencia"].to_list() == ["01/03/2026"] * 5 + [None]
    assert dados["inicio_vigencia"].dtype == pl.String


def test_contratos_valor_ambiguo_derruba_o_arquivo_em_vez_de_adivinhar(
    tmp_path: Path,
) -> None:
    """``R$ 1.234`` (mil duzentos e trinta e quatro reais, ou 1,234?) tem mais de duas
    casas se lido como decimal: a conversão falha e diz qual valor."""
    linhas = [";".join(CONTRATOS_H), _contrato(1, "2025", " R$ 1.234")]
    _gravar(tmp_path / "raw", "contratos", "contratos_2025@20261026.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "valor_contrato" in res.errors[0]


def test_contratos_arquivo_em_windows_1252_com_cnpj_estrangeiro(
    tmp_path: Path,
) -> None:
    linhas = [
        ";".join(CONTRATOS_H),
        _contrato(1, "2021", "10", NR_CNPJ="Instituição estrangeira"),
        _contrato(2, "2021", "10", TP_CONTRATO="Mão de Obra"),
    ]
    _gravar(
        tmp_path / "raw", "contratos", "contratos_2021@20231005.csv", linhas, "cp1252"
    )

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "contratos")
    assert dados["cnpj_empresa"].to_list()[0] == "Instituição estrangeira"
    assert dados["tipo_contrato"].to_list()[1] == "Mão de Obra"


# --- licitações -----------------------------------------------------------------------

LICITACOES_H = [
    "DT_PUBLICACAO",
    "ID_CONTRATACAO_PNCP",
    "ST_INFORMACAO",
    "OG_CONTRATACAO",
    "UG",
    "MD_LICITACAO",
    "VL_ESTIMADO",
    "VL_TOTAL",
    "ST_COMPRA",
]


def _licitacao(data: str, **over: str) -> str:
    base = {
        "DT_PUBLICACAO": data,
        "ID_CONTRATACAO_PNCP": "00000000000000-1-000001/2025",
        "ST_INFORMACAO": "PNCP",
        "OG_CONTRATACAO": "CAPES",
        "UG": "154003",
        "MD_LICITACAO": "Pregao Eletronico",
        "VL_ESTIMADO": "100.00",
        "VL_TOTAL": "90.00",
        "ST_COMPRA": "Homologado",
        **over,
    }
    return _linha(LICITACOES_H, **base)


def test_licitacoes_virada_de_ano_pelo_ano_da_data_em_qualquer_forma(
    tmp_path: Path,
) -> None:
    """O ano é o número de quatro dígitos da data, seja DD/MM/AAAA, M/D/AAAA ou com
    espaço antes: uma edição que atravessa o fim do ano grava uma partição por ano."""
    linhas = [
        ";".join(LICITACOES_H),
        _licitacao("31/12/2024"),
        _licitacao(" 02/01/2025"),
        _licitacao("1/13/2025"),
    ]
    _gravar(tmp_path / "raw", "licitacoes", "licitacoes_2023@20251007.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "licitacoes"
    assert sorted(p.name for p in base.glob("ano=*")) == ["ano=2024", "ano=2025"]
    dados = _ler(tmp_path / "lake", "licitacoes").sort("publicacao_texto")
    assert sorted(dados["publicacao_texto"].to_list()) == [
        "02/01/2025",
        "1/13/2025",
        "31/12/2024",
    ]
    assert check_dataset(base) == []


def test_licitacoes_duas_edicoes_com_formas_de_data_diferentes(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    _gravar(
        raw,
        "licitacoes",
        "licitacoes_2023@20251007.csv",
        [";".join(LICITACOES_H), _licitacao("25/01/2023"), _licitacao("07/02/2024")],
    )
    _gravar(
        raw,
        "licitacoes",
        "licitacoes_2025@20261026.csv",
        [";".join(LICITACOES_H), _licitacao(" 05/04/2025"), _licitacao("5/30/2025")],
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert (res.converted, res.skipped, res.errors) == (3, 0, [])
    base = tmp_path / "lake" / SOURCE_ID / "licitacoes"
    anos = sorted(p.name for p in base.glob("ano=*"))
    assert anos == ["ano=2023", "ano=2024", "ano=2025"]


def test_licitacoes_arquivo_sem_ano_na_data_vai_para_a_quarentena(
    tmp_path: Path,
) -> None:
    linhas = [";".join(LICITACOES_H), _licitacao("25/01/2023"), _licitacao("")]
    _gravar(tmp_path / "raw", "licitacoes", "licitacoes_2023@20251007.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    base = tmp_path / "lake" / SOURCE_ID / "licitacoes"
    assert sorted(p.name for p in base.glob("ano=*")) == [
        "ano=2023",
        "ano=__HIVE_DEFAULT_PARTITION__",
    ]


def test_licitacoes_valor_com_virgula_decimal_derruba_o_arquivo(tmp_path: Path) -> None:
    """A fonte grava ponto decimal; vírgula numa coluna declarada com ponto é erro,
    não um número lido ao contrário."""
    linhas = [";".join(LICITACOES_H), _licitacao("25/01/2023", VL_TOTAL="1.234,56")]
    _gravar(tmp_path / "raw", "licitacoes", "licitacoes_2023@20251007.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    assert "valor_total" in res.errors[0]


# --- colunas que toda edição traz ------------------------------------------------


@pytest.mark.parametrize(
    ("dataset", "arquivo"),
    [
        ("bolsistas-uab", "bolsistas-uab_2024@20251001.csv"),
        ("bolsistas-proeb", "bolsistas-proeb_2025@20261012.csv"),
        ("ofertas-uab", "ofertas-uab_2024@20251016.csv"),
        ("contratos", "contratos_2023@20251007.csv"),
        ("licitacoes", "licitacoes_2025@20261026.csv"),
    ],
)
def test_arquivo_sem_as_colunas_de_todas_as_edicoes_falha_em_vez_de_omitir(
    tmp_path: Path, dataset: str, arquivo: str
) -> None:
    """Um CSV com só duas colunas do contrato não vira Parquet com o resto em branco."""
    from capes_fetcher.lake import contrato

    campos = contrato(dataset).fields[:2]
    header = [f.source_names[0] for f in campos]
    linhas = [";".join(header), ";".join(["2024", "x"])]
    _gravar(tmp_path / "raw", dataset, arquivo, linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    [erro] = res.errors
    assert f"o contrato '{dataset}' exige as colunas" in erro
    assert _parquets(tmp_path / "lake", dataset) == []


def test_contratos_sem_a_moeda_converte_porque_ela_so_existe_em_2021_e_2022(
    tmp_path: Path,
) -> None:
    from test_lake_tipado import CONTRATOS

    linhas = [
        ";".join(CONTRATOS),
        _linha(
            CONTRATOS,
            NR_CNPJ="00.000.000/0001-00",
            NM_EMPRESA="EMPRESA FICTICIA LTDA.",
            NR_CONTRATO="01/2023",
            AN_INICIO_VIGENCIA="2023",
            AN_FIM_VIGENCIA="2024",
            AN_CONTRATO="2023",
            VL_CONTRATO="1000.00",
            TP_CONTRATO="Administrativo",
        ),
    ]
    _gravar(tmp_path / "raw", "contratos", "contratos_2023@20251007.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert (res.converted, res.errors) == (1, [])


# --- valor inesperado não vira nulo calado ----------------------------------------


def test_logico_com_uma_linha_inesperada_em_2000_derruba_o_arquivo(
    tmp_path: Path,
) -> None:
    """1 em 2.000 é menos que a tolerância padrão do motor; aqui a tolerância é zero."""
    h = OFERTAS_2024
    linhas = [_oferta(h, ST_FORMACAO_PROFESSORES="SIM") for _ in range(1999)]
    linhas.append(_oferta(h, ST_FORMACAO_PROFESSORES="Talvez"))
    _gravar_oferta(tmp_path / "raw", "ofertas-uab_2024@20251016.csv", h, linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    [erro] = res.errors
    assert "formacao_professores" in erro and "Talvez" in erro
    assert _parquets(tmp_path / "lake", "ofertas-uab") == []


def test_valor_monetario_com_uma_linha_inesperada_em_2000_derruba_o_arquivo(
    tmp_path: Path,
) -> None:
    linhas = [";".join(CONTRATOS_H)] + [
        _contrato(n, "2025", "1000.00") for n in range(1, 2000)
    ]
    linhas.append(_contrato(2000, "2025", "sem valor"))
    _gravar(tmp_path / "raw", "contratos", "contratos_2025@20261026.csv", linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.converted == 0
    [erro] = res.errors
    assert "valor_contrato" in erro and "sem valor" in erro
    assert _parquets(tmp_path / "lake", "contratos") == []


def test_valor_vazio_continua_nulo_e_nao_conta_como_invalido(tmp_path: Path) -> None:
    h = OFERTAS_2024
    linhas = [
        _oferta(h, ST_FORMACAO_PROFESSORES="NÃO"),
        _oferta(h, ST_FORMACAO_PROFESSORES=""),
    ]
    _gravar_oferta(tmp_path / "raw", "ofertas-uab_2024@20251016.csv", h, linhas)

    res = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "ofertas-uab")
    assert dados["formacao_professores"].to_list() == [False, None]


# --- edições que dividem um ano ---------------------------------------------------


def _contratos(ano_numero: list[tuple[str, int]]) -> list[str]:
    return [";".join(CONTRATOS_H)] + [
        _contrato(n, ano, "1000.00") for ano, n in ano_numero
    ]


def test_era_copiada_com_uma_linha_de_outro_ano_e_recusada(tmp_path: Path) -> None:
    """A segunda edição repete as linhas da primeira e traz uma de outro ano."""
    raw = tmp_path / "raw"
    original = _contratos([("2018", 1), ("2018", 2), ("2019", 3)])
    copia = _contratos([("2018", 1), ("2018", 2), ("2019", 3), ("2020", 4)])
    _gravar(raw, "contratos", "contratos_2017@20230126.csv", original)
    _gravar(raw, "contratos", "contratos_2018@20230126.csv", copia)

    res = converter.convert(raw, tmp_path / "lake")

    assert res.converted == 2  # as partições 2018 e 2019 da primeira edição
    [erro] = res.errors
    assert (
        "contratos_2017@20230126.csv" in erro and "contratos_2018@20230126.csv" in erro
    )
    assert "3 linha(s) inteiramente identica(s)" in erro and "2018, 2019" in erro
    # nada dobrou: as linhas de 2018 e 2019 estão no lake uma vez só
    dados = _ler(tmp_path / "lake", "contratos")
    assert sorted(dados["ano"].to_list()) == [2018, 2018, 2019]


def test_edicoes_que_dividem_um_ano_sem_linha_em_comum_convertem(
    tmp_path: Path,
) -> None:
    """O caso real: o ano 2020 está nas edições 2017 a 2020 e 2021 a 2022."""
    raw = tmp_path / "raw"
    _gravar(
        raw,
        "contratos",
        "contratos_2017@20230126.csv",
        _contratos([("2019", 1), ("2020", 2), ("2020", 3)]),
    )
    _gravar(
        raw,
        "contratos",
        "contratos_2021@20231005.csv",
        _contratos([("2020", 4), ("2021", 5)]),
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert (res.converted, res.errors) == (4, [])
    dados = _ler(tmp_path / "lake", "contratos")
    assert sorted(dados["ano"].to_list()) == [2019, 2020, 2020, 2020, 2021]
    # a segunda rodada reabre o arquivo que divide ano, confere e não acusa nada
    de_novo = converter.convert(raw, tmp_path / "lake")
    assert (de_novo.converted, de_novo.errors) == (0, [])
    assert de_novo.skipped == 4


def test_linhas_repetidas_dentro_do_arquivo_sem_par_convertem(tmp_path: Path) -> None:
    """A repetição interna é do dado; só vale a linha que casa entre dois arquivos."""
    raw = tmp_path / "raw"
    repetida = _contrato(1, "2020", "1000.00")
    _gravar(
        raw,
        "contratos",
        "contratos_2017@20230126.csv",
        [
            ";".join(CONTRATOS_H),
            repetida,
            repetida,
            repetida,
            _contrato(2, "2019", "5.00"),
        ],
    )
    _gravar(
        raw,
        "contratos",
        "contratos_2021@20231005.csv",
        _contratos([("2020", 3), ("2021", 4)]),
    )

    res = converter.convert(raw, tmp_path / "lake")

    assert res.errors == []
    dados = _ler(tmp_path / "lake", "contratos")
    assert dados.filter(pl.col("numero_contrato") == "01/2020").height == 3


def test_dataset_fora_da_regra_nao_confere_copia_entre_arquivos() -> None:
    from capes_fetcher.lake import _SEM_COPIA_ENTRE_ARQUIVOS

    assert {"teses", "programas", "cursos"}.isdisjoint(_SEM_COPIA_ENTRE_ARQUIVOS)
    assert {
        "bolsistas-uab",
        "bolsistas-proeb",
        "ofertas-uab",
        "contratos",
        "licitacoes",
    } == set(_SEM_COPIA_ENTRE_ARQUIVOS)
