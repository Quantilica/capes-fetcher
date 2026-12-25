"""Universal Hive Parquet Lake converter for capes-fetcher.

Each raw CSV (alone or inside a ZIP) lands in ``<lake>/capes/<dataset_id>/ano=<ano>/``,
one Parquet per member and year; the dataset is the first-level folder of the raw tree
(see ``DATASETS``) and the year comes from the year column of each row (``COLUNA_ANO``:
``ano_base`` and its equivalents in the datasets that have another year column).

The Parquet is typed (``quantilica.schema_version`` 2). Each dataset has a column
contract, packaged as ``contratos/<dataset_id>.columns.toml`` and read by
:func:`contrato`: it names the lake columns, matches them to the CSV headers of every
era (``nome_na_fonte``, including the historical synonyms the converter used to
rename) and says how each one is parsed. A column present in only some eras is null in
the others. A CSV column the contract does not declare is an error; so is a value that
does not parse, beyond the contract's tolerance.
"""

from __future__ import annotations

import codecs
import hashlib
import logging
import os
import re
import tempfile
import zipfile
from collections.abc import Callable, Iterator, Sequence
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from functools import cache
from importlib import resources
from pathlib import Path
from typing import IO, NamedTuple, cast

try:
    import polars as pl
    from quantilica.analytics.lake import ConvertResult, LakeWriter, output_id
    from quantilica.analytics.schema import DataContract, fold_name
    from quantilica.core.lake import (
        SCHEMA_VERSION,
        DatasetDescriptor,
        Planned,
        composite_file_key,
        partition_types_for,
        select_current,
    )
except ImportError as exc:
    raise ImportError(
        "capes_fetcher.lake requer o extra 'analysis': "
        "uv add 'capes-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from capes_fetcher import __version__

logger = logging.getLogger(__name__)

SOURCE_ID = "capes"
DATASETS = [
    "teses",
    "programas",
    "cursos",
    "bolsistas-uab",
    "bolsistas-proeb",
    "ofertas-uab",
    "contratos",
    "licitacoes",
]

CONTRACTS_PACKAGE = "capes_fetcher"
CONTRACTS_DIR = "contratos"
CONTRACT_SUFFIX = ".columns.toml"

# Nome, no contrato, da coluna cujo ano define a particao ``ano`` de cada dataset (o
# nome na fonte muda por era: ``AnoBase``, ``AN_BASE``).
ANO_BASE = "ano_base"
COLUNA_ANO = {
    "teses": ANO_BASE,
    "programas": ANO_BASE,
    "cursos": ANO_BASE,
    "bolsistas-uab": "ano",
    "bolsistas-proeb": "ano",
    "ofertas-uab": "ano_inicio_oferta",
    "contratos": "ano_contrato",
    # a data de publicacao e texto: o ano e o numero de quatro digitos dela
    "licitacoes": "publicacao_texto",
}


# Programa de fomento de cada dataset de bolsistas: o arquivo cuja coluna
# ``SG_PROGRAMA`` traz o programa de outro dataset (o ProEB dentro do nome de
# ``bolsistas-uab``, por exemplo) é recusado, em vez de ir para o lake como se fosse
# do dataset. Valor ``(programa, aceita)``: ``aceita`` diz se o valor da linha
# pertence ao dataset.
_PROGRAMA_DO_DATASET: dict[str, tuple[str, Callable[[str], bool]]] = {
    "bolsistas-uab": ("UAB", lambda valor: valor == "UAB"),
    "bolsistas-proeb": ("ProEB", lambda valor: valor != "UAB"),
}


@cache
def contrato(dataset_id: str) -> DataContract:
    """Return the packaged column contract of ``dataset_id`` (cached).

    The contract is ``contratos/<dataset_id>.columns.toml`` inside the package,
    read through :mod:`importlib.resources` so it also works from a wheel.

    Raises:
        FileNotFoundError: The dataset has no packaged contract.
        ContratoInvalido: The contract breaks the rules of a typed contract.
    """
    resource = (
        resources.files(CONTRACTS_PACKAGE)
        / CONTRACTS_DIR
        / f"{dataset_id}{CONTRACT_SUFFIX}"
    )
    if not resource.is_file():
        raise FileNotFoundError(
            f"sem contrato de colunas empacotado para {dataset_id!r}"
        )
    return DataContract.from_toml(resource.read_text(encoding="utf-8"))


def _coluna_ano(columns: Sequence[str], dataset_id: str) -> str | None:
    """Coluna do CSV que traz o ano de ``dataset_id``, pelos nomes na fonte do contrato.

    O casamento ignora caixa, acento e pontuacao, como o do motor; ``None`` quando o
    arquivo nao tem a coluna (o ano vem do nome do arquivo).
    """
    nome = COLUNA_ANO[dataset_id]
    campo = next(f for f in contrato(dataset_id).fields if f.name == nome)
    nomes = {fold_name(n) for n in campo.source_names}
    return next((c for c in columns if fold_name(c) in nomes), None)


def _conferir_programa(lf: pl.LazyFrame, ds_type: str, label: str) -> None:
    """Recusa o arquivo cuja ``SG_PROGRAMA`` é de outro programa que o do dataset.

    Só vale para os datasets de ``_PROGRAMA_DO_DATASET`` e só quando o arquivo traz a
    coluna (no layout de 2024 em diante); o valor vazio não conta.

    Raises:
        ValueError: O arquivo tem linhas de outro programa.
    """
    regra = _PROGRAMA_DO_DATASET.get(ds_type)
    if regra is None:
        return
    programa, aceita = regra
    campo = next(f for f in contrato(ds_type).fields if f.name == "sigla_programa")
    nomes = {fold_name(n) for n in campo.source_names}
    coluna = next(
        (c for c in lf.collect_schema().names() if fold_name(c) in nomes), None
    )
    if coluna is None:
        return
    valores = (
        lf.select(pl.col(coluna).str.strip_chars().str.to_uppercase().alias("valor"))
        .filter(pl.col("valor").is_not_null() & (pl.col("valor") != ""))
        .unique()
        .collect()["valor"]
        .to_list()
    )
    de_fora = sorted(v for v in valores if not aceita(v))
    if de_fora:
        raise ValueError(
            f"a coluna {coluna} traz {', '.join(de_fora)}, e o dataset {ds_type} é só "
            f"do programa {programa}: o arquivo parece ser de outro dataset "
            "(bolsistas do ProEB e da UAB são datasets separados)"
        )


def _one_line(exc: BaseException, limit: int = 1500) -> str:
    """The error message on one line, so a cast failure keeps its column and examples.

    The writer's message for a failed cast lists the columns on the lines after the
    first; keeping only the first would hide which column broke.
    """
    parts = [line.strip() for line in str(exc).splitlines() if line.strip()]
    text = " ".join(parts) if parts else repr(exc)
    return text if len(text) <= limit else text[: limit - 1] + "…"


# --- Leitura em streaming ---------------------------------------------------
_CHUNK = 1 << 20
_UTF8 = "utf-8-sig"
_LEGACY = "cp1252"


def _c1_passthrough(err: UnicodeError) -> tuple[str, int]:
    """Bytes indefinidos no cp1252 viram o controle C1 de mesmo codigo (sem perda
    e sem U+FFFD). Outros erros continuam erros."""
    # ``codecs.register_error`` entrega ``UnicodeError``; aqui so chega
    # ``UnicodeDecodeError`` (o handler e do decodificador).
    assert isinstance(err, UnicodeDecodeError)
    # O decodificador cp1252 do Python reporta o erro com encoding "charmap".
    if err.encoding.lower().replace("-", "").replace("_", "") not in (
        "cp1252",
        "charmap",
    ):
        raise err
    return "".join(chr(b) for b in err.object[err.start : err.end]), err.end


codecs.register_error("quantilica_c1", _c1_passthrough)


def _transcode(
    opener: Callable[[], AbstractContextManager[IO[bytes]]], dest: Path, encoding: str
) -> None:
    decoder = codecs.getincrementaldecoder(encoding)(errors="quantilica_c1")
    with opener() as source, open(dest, "w", encoding="utf-8", newline="") as out:
        while chunk := source.read(_CHUNK):
            out.write(decoder.decode(chunk))
        out.write(decoder.decode(b"", final=True))


def _transcode_to_utf8(
    opener: Callable[[], AbstractContextManager[IO[bytes]]], dest: Path
) -> str:
    """Copia o arquivo para ``dest`` em UTF-8, em blocos (memoria constante).

    Encoding explicito: UTF-8 (com ou sem BOM) estrito; se o arquivo nao for UTF-8
    valido, cp1252 (Windows-1252). Nunca ``errors="replace"``. Devolve o encoding
    usado.
    """
    try:
        _transcode(opener, dest, _UTF8)
        return _UTF8
    except UnicodeDecodeError:
        _transcode(opener, dest, _LEGACY)
        return _LEGACY


def _csv_member_names(path: Path) -> list[str] | None:
    """Nomes dos CSVs do ZIP; ``None`` quando ``path`` nao e um ZIP."""
    with open(path, "rb") as f:
        if not f.read(4).startswith(b"PK"):
            return None
    with zipfile.ZipFile(path) as zf:
        return [
            i.filename
            for i in zf.infolist()
            if not i.is_dir() and i.filename.lower().endswith(".csv")
        ]


@contextmanager
def _member_as_utf8(path: Path, name: str | None) -> Iterator[Path]:
    """CSV de um membro (ou do proprio arquivo) em UTF-8 num diretorio temporario.

    ``QUANTILICA_LAKE_SCRATCH`` move o temporario para outro disco.
    """

    @contextmanager
    def opener() -> Iterator[IO[bytes]]:
        if name is None:
            with open(path, "rb") as fh:
                yield fh
        else:
            with zipfile.ZipFile(path) as zf, zf.open(name) as fh:
                yield fh

    with tempfile.TemporaryDirectory(
        dir=os.environ.get("QUANTILICA_LAKE_SCRATCH") or None
    ) as tmp:
        dest = Path(tmp) / "membro.csv"
        _transcode_to_utf8(opener, dest)
        yield dest


def _detect_separator(csv_path: Path) -> str:
    """``;`` se o cabecalho (primeira linha) o contem, senao ``,``."""
    with open(csv_path, encoding="utf-8", newline="") as fh:
        header = fh.readline()
    return ";" if ";" in header else ","


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


_YEAR_TOKEN = re.compile(r"(?<!\d)((?:19|20)\d{2})(?!\d)")
_ANO_MIN, _ANO_MAX = 1900, 2100


def _declared_year(*names: str) -> int | None:
    """Ano unico declarado no nome do arquivo/membro; ``None`` se nao houver ou se
    houver mais de um (faixa ``2024-2025`` e ambigua e nao vira partição)."""
    for name in names:
        years = {int(y) for y in _YEAR_TOKEN.findall(name.replace("\\", "/"))}
        if len(years) == 1:
            return years.pop()
        if len(years) > 1:
            return None
    return None


def _gemeos(arquivos: Sequence[Path], raiz: Path) -> set[Path]:
    """Arquivos de conteudo identico (sha256) ao de outro que vem antes na ordem.

    So conta dentro do mesmo dataset (pela pasta de 1o nivel de ``raiz``): e a regra
    do conversor,
    que ignora o arquivo cujas particoes e conteudo ja foram gravados por outro
    (``_conferir_colisao``). O primeiro de cada grupo, na ordem dada, e o que
    grava. So se calcula o hash dos que tem o mesmo tamanho.
    """
    por_tamanho: dict[tuple[str | None, int], list[Path]] = {}
    for f in arquivos:
        chave = (_dataset_da_pasta(raiz, f), f.stat().st_size)
        por_tamanho.setdefault(chave, []).append(f)
    gemeos: set[Path] = set()
    for grupo in por_tamanho.values():
        if len(grupo) < 2:
            continue
        vistos: set[str] = set()
        for f in grupo:
            digest = _sha256_file(f)
            if digest in vistos:
                gemeos.add(f)
            vistos.add(digest)
    return gemeos


def _dataset_da_pasta(raiz: Path, arquivo: Path) -> str | None:
    """Dataset de um bruto: a pasta de 1o nivel de ``raiz`` (uma de ``DATASETS``).
    Arquivo na raiz ou em outra pasta nao tem dataset (``None``).

    O nome do arquivo ou do membro do ZIP nao decide: ``recursos`` casaria ``curso``
    e ``discentes-dos-programas`` casaria ``programa``.
    """
    try:
        partes = arquivo.relative_to(raiz).parts
    except ValueError:
        return None
    if len(partes) > 1 and partes[0] in DATASETS:
        return partes[0]
    return None


def _fora_do_lake(raiz: Path, arquivos: Sequence[Path]) -> list[Path]:
    """Os brutos que nao estao numa das pastas de dataset: o conversor os ignora."""
    return [f for f in arquivos if _dataset_da_pasta(raiz, f) is None]


_HIVE_ANO = "ano="

# Datasets cujos arquivos sao edicoes sucessivas de um mesmo conjunto: dois arquivos
# vigentes que dividem um ano e trazem linhas inteiramente identicas dobrariam essas
# linhas no lake, e a conversao recusa o segundo. Teses, programas e cursos ficam como
# estavam: rodam em producao e a regra nao foi conferida contra o dado real deles.
_SEM_COPIA_ENTRE_ARQUIVOS = frozenset(
    {"bolsistas-uab", "bolsistas-proeb", "ofertas-uab", "contratos", "licitacoes"}
)


class _Reivindicado(NamedTuple):
    """Particoes gravadas por um membro de bruto: rotulo, sha256 do CSV e a origem."""

    rotulo: str
    digest: str | None
    raw_file: Path
    membro: str | None


# Particoes ja gravadas por algum bruto: ``(dataset, anos)`` -> ``_Reivindicado``
# (rotulo, sha256 do CSV, origem), ou ``_Adiado`` quando o bruto esta em dia no lake
# e nao foi aberto.
_Claimed = dict[tuple[str, frozenset[int]], "_Reivindicado | _Adiado"]


@dataclass(frozen=True)
class _Adiado:
    """Particao de um bruto em dia no lake, ainda nao conferida contra outros.

    O build sem mudanca nao le o bruto em dia, mas a conferencia de colisao
    (``claimed``) precisa do sha256 do CSV dele quando um segundo arquivo cai nas
    mesmas particoes. O bruto so e aberto nesse caso (``_resolver_adiado``).
    """

    raw_file: Path
    file_key: str


@dataclass
class _Plano:
    """O que um membro vai gravar: quadro lazy (vale so dentro do ``with`` do CSV
    transcodificado), anos das particoes e rotulo do ano declarado no nome."""

    lf: pl.LazyFrame
    anos: list[int | None]
    valid_years: frozenset[int]
    declared: int | None
    digest: str | None


def _anos_declarados(saidas: Sequence[str]) -> dict[str, set[int]]:
    """``{chave de arquivo: anos}`` das saidas declaradas (``ano=AAAA/<chave>``).

    A quarentena (``ano=__HIVE_DEFAULT_PARTITION__``) nao conta, como ``valid_years``
    na conversao.
    """
    anos: dict[str, set[int]] = {}
    for saida in saidas:
        particao, _, chave = saida.partition("/")
        valor = particao[len(_HIVE_ANO) :] if particao.startswith(_HIVE_ANO) else ""
        if chave and valor.isdigit():
            anos.setdefault(chave, set()).add(int(valor))
    return anos


def _resolver_adiado(adiado: _Adiado) -> tuple[str, str | None]:
    """``(rotulo, sha256 do CSV)`` do membro de um bruto em dia (abre o bruto).

    So e chamado quando outro arquivo cai nas mesmas particoes: o mesmo sha256 que
    a conversao do bruto teria registrado em ``claimed``. ``None`` no digest
    quando o membro nao e encontrado (o chamador trata como conteudo diferente).
    """
    raw_file = adiado.raw_file
    try:
        names = _csv_member_names(raw_file)
        for name in [None] if names is None else names:
            if composite_file_key(raw_file, name).lower() == adiado.file_key:
                with _member_as_utf8(raw_file, name) as csv_path:
                    return name or raw_file.name, _sha256_file(csv_path)
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError):
        pass
    return raw_file.name, None


def _localizar_membro(adiado: _Adiado) -> tuple[str, Path, str | None] | None:
    """``(rotulo, bruto, membro)`` do membro de um bruto em dia, ou ``None``."""
    raw_file = adiado.raw_file
    try:
        names = _csv_member_names(raw_file)
        for name in [None] if names is None else names:
            if composite_file_key(raw_file, name).lower() == adiado.file_key:
                return name or raw_file.name, raw_file, name
    except (OSError, zipfile.BadZipFile):
        pass
    return None


def _quadro_dos_anos(lf: pl.LazyFrame, anos: frozenset[int]) -> pl.DataFrame:
    """Linhas dos ``anos``, sem a coluna ``ano`` e com os cabecalhos normalizados."""
    quadro = lf.filter(pl.col("ano").is_in(sorted(anos))).drop("ano").collect()
    return quadro.rename({c: fold_name(c) for c in quadro.columns})


def _linhas_em_comum(
    plano: _Plano,
    rotulo: str,
    raw_file: Path,
    membro: str | None,
    ds_type: str,
    anos: frozenset[int],
) -> int:
    """Linhas do ``plano`` nos ``anos`` que tambem estao, inteiras, no outro membro.

    Compara o texto das celulas (o quadro e lido todo como texto), coluna a coluna;
    os dois arquivos precisam ter as mesmas colunas, senao nao ha linha igual. A
    repeticao dentro de um mesmo arquivo nao conta: so o que casa entre os dois.
    """
    novo = _quadro_dos_anos(plano.lf, anos)
    if novo.height == 0:
        return 0
    with _member_as_utf8(raw_file, membro) as csv_path:
        outro_plano = _planejar(csv_path, ds_type, raw_file, rotulo, com_digest=False)
        if outro_plano is None:
            return 0
        outro = _quadro_dos_anos(outro_plano.lf, anos)
    if set(novo.columns) != set(outro.columns) or outro.height == 0:
        return 0
    return novo.join(
        outro.unique(), on=novo.columns, how="semi", nulls_equal=True
    ).height


def _planejar(
    csv_path: Path,
    ds_type: str,
    raw_file: Path,
    label: str,
    *,
    com_digest: bool,
) -> _Plano | None:
    """Quadro com a coluna ``ano`` e os anos que o membro grava; ``None`` se vazio.

    A coluna ``ano`` so serve para repartir o quadro: sai antes da gravacao
    (``_escrever_anos``), porque a particao e o ``ano=`` do caminho.

    ``com_digest`` calcula o sha256 do CSV (conferencia de colisao), so quando ha
    anos validos.
    """
    # Tudo como texto, com o cabecalho cru da fonte: o esquema nao depende de quantas
    # linhas a inferencia viu, codigos nao perdem zeros a esquerda e os nomes e tipos
    # finais vem do contrato (``write_polars(contract=...)``), que casa o cabecalho de
    # cada era com a mesma coluna.
    lf = pl.scan_csv(
        csv_path,
        separator=_detect_separator(csv_path),
        infer_schema=False,
        encoding="utf8",
    )
    columns = lf.collect_schema().names()
    if lf.head(1).collect().height == 0:
        return None
    _conferir_programa(lf, ds_type, label)

    year_col = _coluna_ano(columns, ds_type)
    declared = _declared_year(label, raw_file.name.split("@", 1)[0])
    if year_col is not None:
        # Ano-base por linha: a coluna manda, nao o nome do arquivo. Linha
        # sem ano valido NAO ganha ano inventado: vai para a particao de
        # quarentena (ano nulo).
        ano = (
            pl.col(year_col)
            .str.extract(r"(?:^|\D)(\d{4})(?:\D|$)", 1)
            .cast(pl.Int32, strict=False)
        )
        ano = pl.when(ano.is_between(_ANO_MIN, _ANO_MAX)).then(ano)
    else:
        if declared is None:
            raise ValueError(
                "sem coluna de ano-base e sem ano unico no nome do arquivo: "
                "particao por ano indeterminada"
            )
        ano = pl.lit(declared, dtype=pl.Int32)
    lf = lf.with_columns(ano.cast(pl.Int32).alias("ano"))

    anos = lf.select("ano").unique().collect()["ano"].to_list()
    if year_col is not None and declared is not None and len(anos) == 1:
        if anos[0] is not None and anos[0] != declared:
            logger.warning(
                "CAPES %s: o nome do arquivo diz %d, mas a coluna de "
                "ano-base traz %d; a particao usa o valor da coluna "
                "(ano=%d)",
                label,
                declared,
                anos[0],
                anos[0],
            )
    valid_years = frozenset(y for y in anos if y is not None)
    digest = _sha256_file(csv_path) if com_digest and valid_years else None
    return _Plano(
        lf, sorted(anos, key=lambda y: (y is None, y)), valid_years, declared, digest
    )


class CapesLakeConverter:
    """Universal Hive Parquet Lake converter for CAPES datasets."""

    def __init__(self, source_id: str = SOURCE_ID) -> None:
        self.source_id = source_id

    def datasets(self) -> list[str]:
        """Return available dataset identifiers."""
        return list(DATASETS)

    def inventory(self, input_dir: Path) -> list[Planned]:
        """O que o conversor faz com cada bruto, para a cobertura da auditoria.

        Arquivo que nao seja ZIP ou CSV e ``nao_tabular``; versao antiga de um bruto
        que tem outra mais nova e ``superado``. Os vigentes do mesmo dataset de
        conteudo identico (sha256) contam como gemeos: o conversor grava o primeiro
        e ignora os seguintes, e o inventario os declara ``gemeo``, para a
        auditoria nao cobrar Parquet. Os demais devem gerar Parquet.
        """
        input_path = Path(input_dir)
        if not input_path.is_dir():
            return []
        arquivos = [
            f
            for f in sorted(input_path.rglob("*"))
            if f.is_file() and not f.name.endswith((".manifest.json", ".tmp"))
        ]
        dados = [f for f in arquivos if f.suffix.lower() in (".zip", ".csv")]
        # ``select_current`` devolve o mesmo tipo que recebe; o TypeVar restrito a
        # ``PurePath`` faz o pyright ler ``PurePath``.
        dentro = [f for f in dados if _dataset_da_pasta(input_path, f)]
        fora = _fora_do_lake(input_path, dados)
        vigentes = cast("list[Path]", select_current(dentro)) + fora
        gemeos = _gemeos(vigentes, input_path)
        atuais = set(vigentes)
        tabulares = set(dados)
        planned: list[Planned] = []
        for f in arquivos:
            if f not in tabulares:
                planned.append(Planned(f, skip_reason="nao_tabular"))
            elif f not in atuais:
                planned.append(Planned(f, skip_reason="superado"))
            elif f in gemeos:
                planned.append(Planned(f, skip_reason="gemeo"))
            else:  # o dataset e a pasta; fora delas o conversor ignora (sem destino)
                planned.append(Planned(f, dataset=_dataset_da_pasta(input_path, f)))
        return planned

    def convert(
        self,
        input_dir: Path,
        lake_dir: Path,
        *,
        datasets: Sequence[str] | None = None,
        force: bool = False,
    ) -> ConvertResult:
        res = ConvertResult()
        input_path = Path(input_dir)
        lake_path = Path(lake_dir)

        if not input_path.exists():
            return res

        target_datasets = set(datasets or DATASETS)

        # Initialize writers with partition ["ano"]
        writers: dict[str, LakeWriter] = {}
        for ds in target_datasets:
            if ds not in DATASETS:
                continue
            descriptor = DatasetDescriptor(
                source_id=self.source_id,
                dataset_id=ds,
                alias=ds.replace("-", "_"),
                partition_keys=["ano"],
                partition_types=partition_types_for(["ano"]),
                schema_version=SCHEMA_VERSION,
            )
            writers[ds] = LakeWriter(
                lake_path / self.source_id / ds, descriptor, force=force
            )

        # (dataset, ano) -> (origem, sha256 do CSV) da primeira origem que gravou
        # a particao; evita duas origens escrevendo o mesmo ano. Um bruto pulado
        # por estar em dia entra como ``_Adiado`` e so e lido se houver colisao.
        claimed: _Claimed = {}

        all_raw_files = [
            f
            for f in input_path.rglob("*")
            if f.is_file() and not f.name.endswith(".manifest.json")
        ]
        # So as pastas de dataset alimentam o lake; o que esta na raiz ou em outra
        # pasta e ignorado, com registro no log.
        pastas = ", ".join(f"{ds}/" for ds in DATASETS)
        for ignorado in _fora_do_lake(input_path, all_raw_files):
            logger.warning(
                "CAPES %s: fora das pastas de dataset (%s); ignorado",
                ignorado.relative_to(input_path).as_posix(),
                pastas,
            )
        # Idem: o TypeVar de ``select_current`` resolve para ``PurePath``.
        active_files = cast(
            "list[Path]",
            select_current(
                [f for f in all_raw_files if _dataset_da_pasta(input_path, f)]
            ),
        )

        for raw_file in active_files:
            # O dataset e a pasta do bruto, para CSV solto e para ZIP (todos os
            # membros CSV do ZIP vao para ele); pasta de outro dataset ou fora
            # de ``datasets`` nao e desta tarefa.
            alvo = _dataset_da_pasta(input_path, raw_file)
            if not alvo or alvo not in writers:
                continue
            candidatos = {alvo: writers[alvo]}
            # Completo no lake: o bruto igual ao registrado nos rodapes, com TODAS
            # as saidas que declarou (um Parquet por membro e ano), e pulado antes
            # de abrir o ZIP, transcodificar ou calcular hash do CSV (o bruto pode
            # estar numa montagem lenta). ``skipped`` e o numero de saidas
            # declaradas, o mesmo que o laco abaixo contaria. Um build
            # interrompido deixa saidas faltando e o bruto e reaberto.
            pendentes: dict[str, LakeWriter] = {}
            for ds, w in candidatos.items():
                # Um Parquet gravado sem o contrato (versao anterior do conversor) ou
                # com outra ``contract_version`` nao conta: o bruto e reconvertido.
                versao = contrato(ds).version
                if not force and w.origin_complete(raw_file, contract_version=versao):
                    saidas = w.origin_outputs(raw_file, contract_version=versao) or []
                    # Anos ja reivindicados por outro bruto que veio antes na
                    # ordem: a colisao tem de ser conferida (erro ou duplicata),
                    # entao o bruto segue o caminho normal, como sem o pulo.
                    if not self._colide_com_reivindicado(claimed, ds, saidas):
                        res.skipped += len(saidas)
                        self._adiar_particoes(claimed, ds, raw_file, saidas)
                        continue
                pendentes[ds] = w
            if not pendentes:
                continue

            try:
                names = _csv_member_names(raw_file)
            except (OSError, zipfile.BadZipFile) as exc:
                res.errors.append(f"CAPES {raw_file.name}: ZIP ilegivel: {exc}")
                continue
            if names is None:  # CSV solto, sem ZIP
                if raw_file.suffix.lower() != ".csv":
                    continue
                members: list[str | None] = [None]
            else:
                members = list(names)

            # Membros por dataset, na ordem do ZIP.
            por_dataset: dict[str, list[str | None]] = {}
            for name in members:
                if alvo in pendentes:
                    por_dataset.setdefault(alvo, []).append(name)

            for ds_type, membros in por_dataset.items():
                self._convert_dataset(
                    pendentes[ds_type], ds_type, raw_file, membros, claimed, res
                )

        return res

    @staticmethod
    def _colide_com_reivindicado(
        claimed: _Claimed, ds_type: str, saidas: Sequence[str]
    ) -> bool:
        """Algum membro do bruto em dia cobre os mesmos anos de um já reivindicado.

        Nos datasets de ``_SEM_COPIA_ENTRE_ARQUIVOS``, dividir só um ano também conta:
        o bruto é reaberto para conferir se as linhas são cópia.
        """
        conjuntos = [frozenset(v) for v in _anos_declarados(saidas).values()]
        if any((ds_type, anos) in claimed for anos in conjuntos):
            return True
        return ds_type in _SEM_COPIA_ENTRE_ARQUIVOS and any(
            ds == ds_type and anos & outros
            for (ds, anos) in claimed
            for outros in conjuntos
        )

    @staticmethod
    def _adiar_particoes(
        claimed: _Claimed, ds_type: str, raw_file: Path, saidas: Sequence[str]
    ) -> None:
        """Registra em ``claimed`` os anos de cada membro de um bruto em dia.

        Os anos vem das saidas declaradas (``ano=AAAA/<chave>``), sem ler o lake;
        o sha256 do CSV so e calculado se houver colisao (``_resolver_adiado``).
        """
        for chave, valores in _anos_declarados(saidas).items():
            claimed.setdefault((ds_type, frozenset(valores)), _Adiado(raw_file, chave))

    def _convert_dataset(
        self,
        writer: LakeWriter,
        ds_type: str,
        raw_file: Path,
        membros: list[str | None],
        claimed: _Claimed,
        res: ConvertResult,
    ) -> None:
        """Converte os membros de um bruto que caem num dataset.

        Cada Parquet declara TODAS as saidas do bruto no dataset (a uniao dos anos
        de todos os membros gravados), para o proximo build so pular o bruto
        quando nenhuma faltar. Com mais de um membro as saidas so se conhecem
        planejando todos antes da primeira escrita (uma passada a mais); com um so,
        a mesma passada planeja e grava. Membro que da erro, ou que e duplicata de
        outro (``skipped``), deixa o bruto sem declaracao: segue sendo reaberto e
        o erro/contagem se repete a cada build, como sempre.
        """
        saidas: list[str] | None = None
        escrever = membros
        if len(membros) > 1:
            uniao: set[str] = set()
            escrever = []
            limpo = True
            for name in membros:
                label = name or raw_file.name
                key = composite_file_key(raw_file, name).lower()
                try:
                    with _member_as_utf8(raw_file, name) as csv_path:
                        plano = _planejar(
                            csv_path, ds_type, raw_file, label, com_digest=True
                        )
                        decisao = self._conferir_colisao(
                            plano, ds_type, label, claimed, res, raw_file, name
                        )
                except Exception as exc:
                    limpo = False
                    res.errors.append(
                        f"Erro ao converter {label} em {raw_file.name}: "
                        f"{_one_line(exc)}"
                    )
                    continue
                if decisao == "duplicado":
                    limpo = False
                elif plano is not None:
                    escrever.append(name)
                    uniao.update(output_id({"ano": y}, key) for y in plano.anos)
            saidas = sorted(uniao) if limpo and uniao else None

        for name in escrever:
            label = name or raw_file.name
            # Cada membro e uma origem propria no lake (chave composta
            # zip+membro): o sha256 do ZIP e o mesmo para todos os membros.
            key = composite_file_key(raw_file, name).lower()
            try:
                with _member_as_utf8(raw_file, name) as csv_path:
                    plano = _planejar(
                        csv_path,
                        ds_type,
                        raw_file,
                        label,
                        com_digest=len(membros) == 1,
                    )
                    if plano is None:
                        continue
                    declaradas = saidas
                    if len(membros) == 1:
                        if (
                            self._conferir_colisao(
                                plano, ds_type, label, claimed, res, raw_file, name
                            )
                            == "duplicado"
                        ):
                            continue
                        declaradas = [output_id({"ano": y}, key) for y in plano.anos]
                    self._escrever_anos(
                        writer, ds_type, raw_file, key, plano, label, declaradas, res
                    )
            except Exception as exc:
                res.errors.append(
                    f"Erro ao converter {label} em {raw_file.name}: {_one_line(exc)}"
                )

    @staticmethod
    def _conferir_colisao(
        plano: _Plano | None,
        ds_type: str,
        label: str,
        claimed: _Claimed,
        res: ConvertResult,
        raw_file: Path,
        membro: str | None,
    ) -> str:
        """``"gravar"``, ``"duplicado"`` (conteudo igual ao de outro; conta
        ``skipped``) ou levanta ``ValueError`` (mesmas particoes, conteudo diferente,
        ou, nos datasets de ``_SEM_COPIA_ENTRE_ARQUIVOS``, linhas iguais num ano
        dividido com outro arquivo).

        Colisao de particoes so quando dois arquivos cobrem exatamente os mesmos anos
        (arquivo inteiro com o nome errado). Anos que apenas se cruzam e a particao
        de quarentena (ano nulo) nao contam: cada arquivo grava com a propria chave e
        nao sobrescreve o outro. Nos datasets de ``_SEM_COPIA_ENTRE_ARQUIVOS`` o
        cruzamento so passa se nenhuma linha inteira se repetir entre os dois arquivos.
        """
        if plano is None or not plano.valid_years:
            return "gravar"
        CapesLakeConverter._conferir_sobreposicao(plano, ds_type, label, claimed)
        other = claimed.get((ds_type, plano.valid_years))
        if isinstance(other, _Adiado):
            other = _resolver_adiado(other)
        anos_txt = ", ".join(str(y) for y in sorted(plano.valid_years))
        if other is not None:
            if other[1] == plano.digest:
                logger.warning(
                    "CAPES %s: conteudo identico a %s, que ja gravou ano=%s; "
                    "arquivo ignorado",
                    label,
                    other[0],
                    anos_txt,
                )
                res.skipped += 1
                return "duplicado"
            raise ValueError(
                f"as particoes ano={anos_txt} de {ds_type} ja foram "
                f"gravadas por {other[0]} com conteudo diferente; confira "
                "o ano-base dos dois arquivos"
            )
        claimed[(ds_type, plano.valid_years)] = _Reivindicado(
            label, plano.digest or "", raw_file, membro
        )
        return "gravar"

    @staticmethod
    def _conferir_sobreposicao(
        plano: _Plano, ds_type: str, label: str, claimed: _Claimed
    ) -> None:
        """Recusa o arquivo que repete linhas inteiras de outro num ano dividido.

        So nos datasets de ``_SEM_COPIA_ENTRE_ARQUIVOS`` e so quando algum ano
        e dividido (``claimed`` nao e lido nem o outro arquivo e aberto sem isso).
        O arquivo de ordem anterior ja esta no lake; o recusado e o segundo, e a
        mensagem nomeia os dois.

        Raises:
            ValueError: Os dois arquivos trazem linhas identicas no ano dividido.
        """
        if ds_type not in _SEM_COPIA_ENTRE_ARQUIVOS:
            return
        for (ds, anos), outro in list(claimed.items()):
            comuns = anos & plano.valid_years
            if ds != ds_type or anos == plano.valid_years or not comuns:
                continue
            if isinstance(outro, _Adiado):
                achado = _localizar_membro(outro)
                if achado is None:
                    continue
                rotulo, raw_file, membro = achado
            else:
                rotulo, raw_file, membro = outro.rotulo, outro.raw_file, outro.membro
            n = _linhas_em_comum(plano, rotulo, raw_file, membro, ds_type, comuns)
            if n:
                anos_txt = ", ".join(str(y) for y in sorted(comuns))
                raise ValueError(
                    f"{label} e {rotulo} de {ds_type} dividem o ano {anos_txt} e "
                    f"trazem {n} linha(s) inteiramente identica(s) nele: gravar as "
                    f"duas dobraria essas linhas. {label} nao foi gravado ({rotulo} "
                    "ja esta no lake); confira se um dos arquivos e copia do outro. "
                    "Fica o primeiro na ordem dos caminhos, nao necessariamente o "
                    "mais novo, e o recusado perde tambem as linhas que nao se "
                    "repetem: retire do bruto a edicao que nao vale e reconverta"
                )

    @staticmethod
    def _escrever_anos(
        writer: LakeWriter,
        ds_type: str,
        raw_file: Path,
        key: str,
        plano: _Plano,
        label: str,
        declaradas: list[str] | None,
        res: ConvertResult,
    ) -> None:
        """Escreve um membro, uma particao ``ano`` por vez (lazy, streaming)."""
        for year in plano.anos:
            part = plano.lf.filter(
                pl.col("ano").is_null() if year is None else pl.col("ano") == year
            ).drop("ano")
            if year is None:
                n = part.select(pl.len()).collect().item()
                logger.warning(
                    "CAPES %s: %d linha(s) sem ano valido na particao de "
                    "quarentena ano=__HIVE_DEFAULT_PARTITION__",
                    label,
                    n,
                )
            written = writer.write_polars(
                part,
                src=raw_file,
                partitions={"ano": year},
                file_key_name=key,
                contract=contrato(ds_type),
                converter=f"capes-fetcher {__version__}",
                origin_outputs=declaradas,
            )
            if written.status == "skipped":
                res.skipped += 1
            else:
                res.converted += 1


converter = CapesLakeConverter()
