"""Tests for capes-fetcher lake converter."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import polars as pl
import pyarrow.parquet as pq
from quantilica.analytics.lake import check_dataset

from capes_fetcher.lake import converter


def test_converter_metadata() -> None:
    """Verify converter source_id and dataset list."""
    assert converter.source_id == "capes"
    datasets = converter.datasets()
    assert "teses" in datasets
    assert "programas" in datasets
    assert "cursos" in datasets


def test_converter_empty_dir(tmp_path: Path) -> None:
    """Test convert with empty input directory."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    lake_dir = tmp_path / "lake"
    lake_dir.mkdir()

    res = converter.convert(raw_dir, lake_dir)
    assert res.converted == 0
    assert not res.errors


def test_convert_teses_three_eras(tmp_path: Path) -> None:
    """Test converting teses from all three eras to canonical schema and Hive lake."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    lake_dir = tmp_path / "lake"
    lake_dir.mkdir()

    # Era 1 (1987-2012): CamelCase
    csv_era1 = (
        "AnoBase;CodigoPrograma;Autor;TituloTese;Orientador_1;DocumentoDiscente\n"
        "2010;33001P1;PESSOA FICTICIA 3;ESTUDO DADOS;PESSOA FICTICIA 4;"
        "00000000000\n"
    )
    (raw_dir / "dados_2010@20261101.csv").write_text(csv_era1, encoding="latin-1")

    # Era 2 (2013-2023): SNAKE_UPPER
    csv_era2 = (
        "AN_BASE;CD_PROGRAMA;NM_AUTOR;NM_PRODUCAO;NM_ORIENTADOR;NR_DOCUMENTO_DISCENTE\n"
        "2018;33001P1;PESSOA FICTICIA 1;ANALISE SISTEMAS;PESSOA FICTICIA 2;"
        "00000000000\n"
    )
    file_era2 = raw_dir / "br-capes-btd-2018@20261101.csv"
    file_era2.write_text(csv_era2, encoding="latin-1")

    # Era 3 (2024+): SNAKE_UPPER with CD_ENTIDADE_CAPES
    csv_era3 = (
        "AN_BASE;CD_PROGRAMA;CD_ENTIDADE_CAPES;NM_AUTOR;NM_PRODUCAO;DS_ABSTRACT\n"
        "2024;33001010001P1;10001;PESSOA FICTICIA 5;INTELIGENCIA ARTIFICIAL;"
        "RESUMO EXPANDIDO\n"
    )
    zip_era3 = raw_dir / "br-capes-btd-2024@20261101.zip"
    with zipfile.ZipFile(zip_era3, "w") as zf:
        zf.writestr("br-capes-btd-2024-2025-12-01.csv", csv_era3.encode("latin-1"))

    res = converter.convert(raw_dir.parent, lake_dir)
    assert res.converted == 3
    assert not res.errors

    ds_dir = lake_dir / "capes" / "teses"
    errors = check_dataset(ds_dir)
    assert not errors, f"check_dataset errors: {errors}"

    # Verify partition directories
    p_2010 = ds_dir / "ano=2010"
    p_2018 = ds_dir / "ano=2018"
    p_2024 = ds_dir / "ano=2024"
    assert p_2010.is_dir()
    assert p_2018.is_dir()
    assert p_2024.is_dir()

    # Read each partition and verify canonical schema mapping
    df_2010 = pl.read_parquet(list(p_2010.glob("*.parquet"))[0])
    assert "ano_base" in df_2010.columns
    assert "codigo_programa" in df_2010.columns
    assert "nome_discente" in df_2010.columns
    assert "titulo" in df_2010.columns
    assert "nome_orientador_1" in df_2010.columns
    assert "cpf_discente" in df_2010.columns
    assert df_2010["nome_discente"][0] == "PESSOA FICTICIA 3"

    df_2018 = pl.read_parquet(list(p_2018.glob("*.parquet"))[0])
    assert "ano_base" in df_2018.columns
    assert "codigo_programa" in df_2018.columns
    assert "nome_discente" in df_2018.columns
    assert "titulo" in df_2018.columns
    assert df_2018["nome_discente"][0] == "PESSOA FICTICIA 1"

    df_2024 = pl.read_parquet(list(p_2024.glob("*.parquet"))[0])
    assert "ano_base" in df_2024.columns
    assert "codigo_ies" in df_2024.columns
    assert "nome_discente" in df_2024.columns
    assert "titulo" in df_2024.columns
    assert "resumo_ingles" in df_2024.columns
    assert df_2024["nome_discente"][0] == "PESSOA FICTICIA 5"


def test_convert_programas_and_cursos(tmp_path: Path) -> None:
    """Test converting cadastral programas and cursos datasets."""
    raw_dir = tmp_path / "raw"
    (raw_dir / "programas").mkdir(parents=True)
    (raw_dir / "cursos").mkdir(parents=True)
    lake_dir = tmp_path / "lake"
    lake_dir.mkdir()

    csv_programas = (
        "AN_BASE;CD_PROGRAMA_IES;NM_PROGRAMA_IES;SG_ENTIDADE_ENSINO\n"
        "2023;33001010001P1;COMPUTACAO;USP\n"
    )
    (raw_dir / "programas" / "programas_pos_graduacao_2023@20261101.csv").write_text(
        csv_programas, encoding="latin-1"
    )

    csv_cursos = (
        "AN_BASE;CD_CURSO_PPG;NM_CURSO;CD_PROGRAMA_IES\n"
        "2023;1001;DOUTORADO EM COMPUTACAO;33001010001P1\n"
    )
    (raw_dir / "cursos" / "cursos_pos_graduacao_2023@20261101.csv").write_text(
        csv_cursos, encoding="latin-1"
    )

    res = converter.convert(raw_dir, lake_dir)
    assert res.converted == 2
    assert not res.errors

    ds_programas = lake_dir / "capes" / "programas"
    assert not check_dataset(ds_programas)
    assert (ds_programas / "ano=2023").is_dir()

    ds_cursos = lake_dir / "capes" / "cursos"
    assert not check_dataset(ds_cursos)
    assert (ds_cursos / "ano=2023").is_dir()


def test_convert_teses_utf8_encoding(tmp_path: Path) -> None:
    """Test that UTF-8 files with non-ASCII characters are parsed without mojibake."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    lake_dir = tmp_path / "lake"
    lake_dir.mkdir()

    csv_utf8 = (
        "AN_BASE;CD_PROGRAMA;NM_AUTOR;NM_PRODUCAO;NM_ORIENTADOR\n"
        "2024;33001P1;PESSOA FICTICIA 6 DA CONCEIÇÃO;AVALIAÇÃO DE DADOS;"
        "PESSOA FICTICIA 7 CLÁUDIA\n"
    )
    (raw_dir / "br-capes-btd-2024@20261101.csv").write_text(csv_utf8, encoding="utf-8")

    res = converter.convert(raw_dir.parent, lake_dir)
    assert res.converted == 1
    assert not res.errors

    p = lake_dir / "capes" / "teses" / "ano=2024"
    df = pl.read_parquet(list(p.glob("*.parquet"))[0])
    assert df["nome_discente"][0] == "PESSOA FICTICIA 6 DA CONCEIÇÃO"
    assert df["titulo"][0] == "AVALIAÇÃO DE DADOS"


def _partitions(ds_dir: Path) -> dict[str, int]:
    """Linhas por diretório de partição ``ano=...``."""
    return {
        d.name: sum(pl.read_parquet(f).height for f in d.glob("*.parquet"))
        for d in sorted(ds_dir.glob("ano=*"))
    }


def test_multi_year_csv_is_split_per_row(tmp_path: Path) -> None:
    """Regressão A4: CSV multi-ano era gravado inteiro na partição da 1ª linha."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    csv = (
        "AN_BASE;CD_PROGRAMA;NM_AUTOR;NM_PRODUCAO\n"
        "2019;1;A;T1\n2020;2;B;T2\n2020;3;C;T3\n2021;4;D;T4\n"
    )
    (raw_dir / "br-capes-btd-2019-2021@20261101.csv").write_text(csv, "utf-8")

    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors
    assert res.converted == 3
    ds = tmp_path / "lake" / "capes" / "teses"
    assert not check_dataset(ds)
    assert _partitions(ds) == {"ano=2019": 1, "ano=2020": 2, "ano=2021": 1}


def test_row_without_valid_year_goes_to_quarantine(tmp_path: Path, caplog) -> None:
    """Linha sem ano válido não ganha ano inventado (antes: fallback 2024)."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    csv = "AN_BASE;CD_PROGRAMA;NM_AUTOR\n2020;1;A\n;2;B\n;3;C\n"
    (raw_dir / "br-capes-btd-2020@20261101.csv").write_text(csv, "utf-8")

    with caplog.at_level("WARNING"):
        res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors
    ds = tmp_path / "lake" / "capes" / "teses"
    parts = _partitions(ds)
    assert parts["ano=2020"] == 1
    assert parts["ano=__HIVE_DEFAULT_PARTITION__"] == 2
    assert "2 linha(s) sem ano valido" in caplog.text


def test_garbage_year_is_a_cast_error_naming_the_column(tmp_path: Path) -> None:
    """Ano-base que nao e numero nao vai para a quarentena em silencio: o motor
    derruba a particao com o nome da coluna e os exemplos (o vazio vai para a
    quarentena, ver o teste anterior). As particoes de ano valido ja foram gravadas."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    csv = "AN_BASE;CD_PROGRAMA;NM_AUTOR\n2020;1;A\nxx;2;B\n"
    (raw_dir / "br-capes-btd-2020@20261101.csv").write_text(csv, "utf-8")

    res = converter.convert(raw_dir.parent, tmp_path / "lake")

    assert len(res.errors) == 1
    assert "ano_base" in res.errors[0]
    assert "xx" in res.errors[0]


def test_no_year_anywhere_is_an_error_not_2024(tmp_path: Path) -> None:
    """Sem coluna de ano e sem ano no nome: erro contado, nada gravado."""
    raw_dir = tmp_path / "raw" / "programas"
    raw_dir.mkdir(parents=True)
    (raw_dir / "programas_pos_graduacao@20261101.csv").write_text(
        "CD_PROGRAMA_IES;NM_PROGRAMA_IES\n1;X\n", "utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert res.converted == 0
    assert len(res.errors) == 1
    assert not list((tmp_path / "lake").rglob("ano=*"))


def test_year_declared_in_filename_when_no_year_column(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "programas"
    raw_dir.mkdir(parents=True)
    (raw_dir / "programas_pos_graduacao_2022@20261101.csv").write_text(
        "CD_PROGRAMA_IES;NM_PROGRAMA_IES\n1;X\n2;Y\n", "utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors
    ds = tmp_path / "lake" / "capes" / "programas"
    assert _partitions(ds) == {"ano=2022": 2}


def test_teses_with_both_entity_columns_is_an_explicit_error(tmp_path: Path) -> None:
    """CD_ENTIDADE_ENSINO e CD_ENTIDADE_CAPES sao sinonimos de ``codigo_ies``: um
    arquivo com os dois falha, nomeando as duas colunas (nenhum arquivo real traz as
    duas); nada e gravado."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    csv = (
        "AN_BASE;CD_ENTIDADE_ENSINO;CD_ENTIDADE_CAPES;NM_AUTOR;NM_PRODUCAO\n"
        "2024;ENS1;CAP1;ANA;TITULO\n"
    )
    (raw_dir / "br-capes-btd-2024@20261101.csv").write_text(csv, "utf-8")

    res = converter.convert(raw_dir.parent, tmp_path / "lake")

    assert res.converted == 0
    assert len(res.errors) == 1
    assert "CD_ENTIDADE_ENSINO" in res.errors[0]
    assert "CD_ENTIDADE_CAPES" in res.errors[0]
    assert "codigo_ies" in res.errors[0]


def test_zip_with_multiple_members_writes_all(tmp_path: Path) -> None:
    """Cada membro do ZIP é uma origem própria (mesmo sha256 do ZIP)."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    zpath = raw_dir / "br-capes-btd-2018-2019@20261101.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("br-capes-btd-2018.csv", "AN_BASE;NM_AUTOR\n2018;A\n2018;B\n")
        zf.writestr("br-capes-btd-2019.csv", "AN_BASE;NM_AUTOR\n2019;C\n")
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors
    ds = tmp_path / "lake" / "capes" / "teses"
    assert _partitions(ds) == {"ano=2018": 2, "ano=2019": 1}


def test_latin1_csv_decodes_without_replacement_char(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "br-capes-btd-2020@20261101.csv").write_bytes(
        "AN_BASE;NM_AUTOR\n2020;PESSOA FICTICIA AÇÃO\n".encode("latin-1")
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors
    p = tmp_path / "lake" / "capes" / "teses" / "ano=2020"
    df = pl.read_parquet(next(p.glob("*.parquet")))
    assert df["nome_discente"][0] == "PESSOA FICTICIA AÇÃO"


def test_reconversion_is_idempotent(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "br-capes-btd-2019-2020@20261101.csv").write_text(
        "AN_BASE;NM_AUTOR\n2019;A\n2020;B\n", "utf-8"
    )
    converter.convert(raw_dir.parent, tmp_path / "lake")
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert res.converted == 0
    assert res.skipped == 2


def test_cp1252_com_bytes_indefinidos_nao_quebra(tmp_path: Path) -> None:
    """Bytes 0x8d/0x90 (indefinidos no cp1252, 'charmap codec can't decode') viram
    o controle C1 de mesmo código: sem perda de linha e sem U+FFFD."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    corpo = (
        b"AN_BASE;NM_AUTOR\n1990;PESSOA FICTICIA \xc3 \x8d\n"
        b"1990;PESSOA FICTICIA \x90 A\xc7O\n"
    )
    (raw_dir / "teses_1990@20261101.csv").write_bytes(corpo)
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    ds = tmp_path / "lake" / "capes" / "teses"
    assert _partitions(ds) == {"ano=1990": 2}
    df = pl.read_parquet(next((ds / "ano=1990").glob("*.parquet")))
    assert df["nome_discente"][0].startswith("PESSOA FICTICIA Ã ")
    assert not any("�" in v for v in df["nome_discente"])


def test_teses_sem_coluna_de_ano_usa_ano_do_nome(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "teses_1992@20261101.csv").write_bytes(
        b"NM_AUTOR;DS_RESUMO\nPESSOA FICTICIA \xc3;texto \x8d\n"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    assert _partitions(tmp_path / "lake" / "capes" / "teses") == {"ano=1992": 1}


def test_nomes_reais_do_fetcher_programas_e_cursos(tmp_path: Path) -> None:
    """Nomes locais gerados pelo fetcher: ``<base_id>_<ano>@AAAAMMDD.csv``."""
    raw_dir = tmp_path / "raw"
    (raw_dir / "programas").mkdir(parents=True)
    (raw_dir / "cursos").mkdir(parents=True)
    (raw_dir / "programas" / "programas_2013@20261101.csv").write_bytes(
        b"AN_BASE;NM_PROGRAMA_IES\n2013;COMPUTA\xc7\xc3O\n"
    )
    (raw_dir / "cursos" / "cursos_2017@20261101.csv").write_bytes(
        b"NM_CURSO;CD_CURSO_PPG\nDOUTORADO;1\n"
    )
    res = converter.convert(raw_dir, tmp_path / "lake")
    assert not res.errors, res.errors
    assert _partitions(tmp_path / "lake" / "capes" / "programas") == {"ano=2013": 1}
    assert _partitions(tmp_path / "lake" / "capes" / "cursos") == {"ano=2017": 1}


_CURSOS_CSV = "AN_BASE;CD_CURSO_PPG;NM_CURSO\n2015;1;MESTRADO A\n2015;2;DOUTORADO B\n"


def test_cursos_particiona_pelo_an_base_da_coluna(tmp_path: Path, caplog) -> None:
    """Dois arquivos com o mesmo conteudo (an_base=2015) e nomes 2013 e 2015:
    a particao vem da coluna, nao do nome, e nao ha duplicacao."""
    raw_dir = tmp_path / "raw" / "cursos"
    raw_dir.mkdir(parents=True)
    for nome in ("cursos_2013@20230126.csv", "cursos_2015@20230126.csv"):
        (raw_dir / nome).write_text(_CURSOS_CSV, encoding="utf-8")
    with caplog.at_level("WARNING"):
        res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    assert _partitions(tmp_path / "lake" / "capes" / "cursos") == {"ano=2015": 2}
    assert any("cursos_2013" in r.getMessage() for r in caplog.records)


def test_cursos_nome_diverge_da_coluna_avisa_e_usa_a_coluna(
    tmp_path: Path, caplog
) -> None:
    raw_dir = tmp_path / "raw" / "cursos"
    raw_dir.mkdir(parents=True)
    (raw_dir / "cursos_2013@20230126.csv").write_text(_CURSOS_CSV, encoding="utf-8")
    with caplog.at_level("WARNING"):
        res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    assert _partitions(tmp_path / "lake" / "capes" / "cursos") == {"ano=2015": 2}
    assert any("coluna" in r.getMessage() for r in caplog.records)


def test_programas_particiona_pelo_an_base_da_coluna(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "programas"
    raw_dir.mkdir(parents=True)
    (raw_dir / "programas_2014@20230126.csv").write_text(
        "AN_BASE;CD_PROGRAMA_IES\n2016;P1\n", encoding="utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    assert _partitions(tmp_path / "lake" / "capes" / "programas") == {"ano=2016": 1}


def test_mesma_particao_com_conteudo_diferente_e_erro(tmp_path: Path) -> None:
    """Dois arquivos que caem na mesma particao com conteudos diferentes: o
    segundo nao e gravado e o erro e explicito (nada e misturado em silencio)."""
    raw_dir = tmp_path / "raw" / "cursos"
    raw_dir.mkdir(parents=True)
    (raw_dir / "cursos_2013@20230126.csv").write_text(_CURSOS_CSV, encoding="utf-8")
    (raw_dir / "cursos_2015@20230126.csv").write_text(
        "AN_BASE;CD_CURSO_PPG;NM_CURSO\n2015;9;OUTRO\n", encoding="utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert len(res.errors) == 1
    assert "ano=2015" in res.errors[0]
    assert _partitions(tmp_path / "lake" / "capes" / "cursos") == {"ano=2015": 2}


def test_teses_com_linha_de_quarentena_em_dois_arquivos_grava_ambos(
    tmp_path: Path,
) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "teses_2013@20261101.csv").write_text(
        "AN_BASE;NM_PRODUCAO\n2013;A\n;B\n", encoding="utf-8"
    )
    (raw_dir / "teses_2014@20261101.csv").write_text(
        "AN_BASE;NM_PRODUCAO\n2014;C\n;D\n", encoding="utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    parts = _partitions(tmp_path / "lake" / "capes" / "teses")
    assert parts["ano=2013"] == 1
    assert parts["ano=2014"] == 1
    assert sum(parts.values()) == 4


def test_arquivo_com_linha_de_outro_ano_nao_e_perdido(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "teses_2014@20261101.csv").write_text(
        "AN_BASE;NM_PRODUCAO\n2014;A\n", encoding="utf-8"
    )
    (raw_dir / "teses_2015@20261101.csv").write_text(
        "AN_BASE;NM_PRODUCAO\n2015;B\n2014;C\n", encoding="utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    parts = _partitions(tmp_path / "lake" / "capes" / "teses")
    assert parts == {"ano=2014": 2, "ano=2015": 1}


def test_teses_separa_resumo_portugues_de_abstract_ingles(tmp_path: Path) -> None:
    """Layout novo (2013+): DS_RESUMO (portugues) -> resumo; DS_ABSTRACT (ingles)
    -> abstract. Nenhuma coluna sobrescreve a outra."""
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "teses_2018@20261101.csv").write_text(
        "AN_BASE;NM_PRODUCAO;DS_ABSTRACT;DS_RESUMO\n"
        "2018;TITULO;THIS STUDY APPROACHES;ESTE ESTUDO ABORDA\n",
        encoding="utf-8",
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    df = pl.read_parquet(
        list((tmp_path / "lake" / "capes" / "teses" / "ano=2018").glob("*.parquet"))
    )
    assert df["resumo"][0] == "ESTE ESTUDO ABORDA"
    assert df["resumo_ingles"][0] == "THIS STUDY APPROACHES"
    assert "ds_resumo" not in df.columns
    assert "ds_abstract" not in df.columns


def test_teses_layout_antigo_mantem_resumo(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "teses"
    raw_dir.mkdir(parents=True)
    (raw_dir / "teses_2010@20261101.csv").write_text(
        "AnoBase;TituloTese;ResumoTese\n2010;T;RESUMO ANTIGO\n", encoding="utf-8"
    )
    res = converter.convert(raw_dir.parent, tmp_path / "lake")
    assert not res.errors, res.errors
    [parquet] = (tmp_path / "lake" / "capes" / "teses" / "ano=2010").glob("*.parquet")
    df = pl.read_parquet(parquet)
    assert df["resumo"][0] == "RESUMO ANTIGO"
    # o layout antigo não tem resumo em inglês: coluna omitida, não gravada como nula
    assert "resumo_ingles" not in df.columns
    faltam = json.loads(pq.read_schema(parquet).metadata[b"quantilica.missing_columns"])
    assert "resumo_ingles" in faltam


# Nomes de pacote do CKAN e membros de ZIP que o roteamento por trecho do nome
# classificava errado: "recursos" casa "curso"; "discentes-dos-programas" casa
# "programa"; "tese" aparece em "sinteses" etc.
_NOMES_AMBIGUOS = [
    "recursos-humanos-da-capes_2020@20261101.csv",
    "2020-discentes-dos-programas-de-pos-graduacao_2020@20261101.csv",
    "docentes-dos-programas_2021@20261101.csv",
    "cursos-de-programas_2019@20261101.csv",
    "indicadores-de-teses-e-programas_2018@20261101.csv",
]


def test_nomes_ambiguos_seguem_a_pasta_e_nao_o_nome(tmp_path: Path) -> None:
    """O dataset e a pasta de 1o nivel: o nome do arquivo nao decide."""
    raw = tmp_path / "raw"
    for pasta, nome in zip(
        ("teses", "cursos", "teses", "programas", "cursos"),
        _NOMES_AMBIGUOS,
        strict=True,
    ):
        (raw / pasta).mkdir(parents=True, exist_ok=True)
        (raw / pasta / nome).write_text(
            f"AN_BASE;CD_PROGRAMA;NM_AUTOR;NM_PRODUCAO\n2020;1;{len(nome)};B\n",
            "utf-8",
        )
    plano = {
        p.path.relative_to(raw).as_posix(): p.dataset for p in converter.inventory(raw)
    }
    assert plano == {
        f"teses/{_NOMES_AMBIGUOS[0]}": "teses",
        f"cursos/{_NOMES_AMBIGUOS[1]}": "cursos",
        f"teses/{_NOMES_AMBIGUOS[2]}": "teses",
        f"programas/{_NOMES_AMBIGUOS[3]}": "programas",
        f"cursos/{_NOMES_AMBIGUOS[4]}": "cursos",
    }


def test_zip_em_pasta_vai_inteiro_para_o_dataset_da_pasta(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    (raw / "cursos").mkdir(parents=True)
    with zipfile.ZipFile(raw / "cursos" / "pacote@20261101.zip", "w") as zf:
        zf.writestr(
            "discentes-dos-programas_2020.csv", "AN_BASE;CD_CURSO_PPG\n2020;1\n2020;2\n"
        )
        zf.writestr("recursos_2021.csv", "AN_BASE;CD_CURSO_PPG\n2021;3\n")
    res = converter.convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert res.converted == 2
    assert _partitions(tmp_path / "lake" / "capes" / "cursos") == {
        "ano=2020": 2,
        "ano=2021": 1,
    }
    assert not (tmp_path / "lake" / "capes" / "programas").exists()


def test_fora_das_tres_pastas_e_ignorado_com_registro(tmp_path: Path, caplog) -> None:
    raw = tmp_path / "raw"
    (raw / "outros").mkdir(parents=True)
    (raw / "outros" / "cursos_2020@20261101.csv").write_text(
        "AN_BASE;CD_CURSO_PPG\n2020;1\n", "utf-8"
    )
    (raw / "programas_2020@20261101.csv").write_text(
        "AN_BASE;NM_PROGRAMA_IES\n2020;P\n", "utf-8"
    )
    with caplog.at_level("WARNING", logger="capes_fetcher.lake"):
        res = converter.convert(raw, tmp_path / "lake")
    assert (res.converted, res.skipped, res.errors) == (0, 0, [])
    assert not list((tmp_path / "lake").rglob("*.parquet"))
    avisos = " ".join(r.getMessage() for r in caplog.records)
    assert "outros/cursos_2020@20261101.csv" in avisos
    assert "programas_2020@20261101.csv" in avisos
    # o inventario nao os promete como Parquet de nenhum dataset
    plano = {p.path.name: (p.dataset, p.skip_reason) for p in converter.inventory(raw)}
    assert plano["cursos_2020@20261101.csv"] == (None, None)
    assert plano["programas_2020@20261101.csv"] == (None, None)


def test_zip_sem_csv_nao_e_lido_como_csv(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "teses"
    raw.mkdir(parents=True)
    with zipfile.ZipFile(raw / "br-capes-btd-2020@20261101.zip", "w") as zf:
        zf.writestr("leia-me.txt", "AN_BASE;NM_AUTOR\n2020;PESSOA FICTICIA\n")

    res = converter.convert(raw.parent, tmp_path / "lake")

    assert (res.converted, res.skipped, res.errors) == (0, 0, [])
    assert not list((tmp_path / "lake").rglob("*.parquet"))


def test_csv_que_nao_e_utf8_e_lido_como_cp1252(tmp_path: Path) -> None:
    """``0x92`` e ``0x80`` são ``’`` e ``€`` no cp1252, e controles no latin-1."""
    raw = tmp_path / "raw" / "teses"
    raw.mkdir(parents=True)
    (raw / "br-capes-btd-2020@20261101.csv").write_bytes(
        "AN_BASE;NM_AUTOR\n2020;D\u2019OESTE \u20ac\n".encode("cp1252")
    )

    res = converter.convert(raw.parent, tmp_path / "lake")

    assert not res.errors, res.errors
    (parte,) = (tmp_path / "lake").rglob("*.parquet")
    assert "D\u2019OESTE \u20ac" in pl.read_parquet(parte).row(0)
