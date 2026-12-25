"""Tests for the typed Parquet of the CAPES lake (column contracts)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from importlib import resources
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")

import polars as pl  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset, output_id  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract, fold_name  # noqa: E402

from capes_fetcher.lake import DATASETS, SOURCE_ID, contrato, converter  # noqa: E402

# --- cabeçalhos reais (um por era) e linhas sintéticas -----------------------------

CURSOS = (
    "AN_BASE;NM_GRANDE_AREA_CONHECIMENTO;NM_AREA_CONHECIMENTO;NM_SUBAREA_CONHECIMENTO;"
    "NM_ESPECIALIDADE;CD_AREA_AVALIACAO;NM_AREA_AVALIACAO;CD_ENTIDADE_CAPES;"
    "CD_ENTIDADE_EMEC;SG_ENTIDADE_ENSINO;NM_ENTIDADE_ENSINO;CS_STATUS_JURIDICO;"
    "DS_DEPENDENCIA_ADMINISTRATIVA;DS_ORGANIZACAO_ACADEMICA;NM_REGIAO;SG_UF_PROGRAMA;"
    "NM_MUNICIPIO_PROGRAMA_IES;CD_PROGRAMA_IES;NM_PROGRAMA_IES;CD_CURSO_PPG;NM_CURSO;"
    "NM_GRAU_CURSO;CD_CONCEITO_CURSO;AN_INICIO_PREVISTO;DS_SITUACAO_CURSO;"
    "DT_SITUACAO_CURSO;ID_ADD_FOTO_PROGRAMA_IES;ID_ADD_FOTO_PROGRAMA"
).split(";")

PROGRAMAS_2013 = (
    "AN_BASE;NM_GRANDE_AREA_CONHECIMENTO;NM_AREA_CONHECIMENTO;NM_SUBAREA_CONHECIMENTO;"
    "NM_ESPECIALIDADE;CD_AREA_AVALIACAO;NM_AREA_AVALIACAO;CD_ENTIDADE_CAPES;"
    "CD_ENTIDADE_EMEC;SG_ENTIDADE_ENSINO;NM_ENTIDADE_ENSINO;CS_STATUS_JURIDICO;"
    "DS_DEPENDENCIA_ADMINISTRATIVA;DS_ORGANIZACAO_ACADEMICA;NM_REGIAO;"
    "NM_MUNICIPIO_PROGRAMA_IES;NM_MODALIDADE_PROGRAMA;CD_PROGRAMA_IES;NM_PROGRAMA_IES;"
    "NM_PROGRAMA_IDIOMA;SG_UF_PROGRAMA;NM_GRAU_PROGRAMA;CD_CONCEITO_PROGRAMA;"
    "ANO_INICIO_PROGRAMA;AN_INICIO_CURSO;IN_REDE;SG_ENTIDADE_ENSINO_REDE;"
    "DS_SITUACAO_PROGRAMA;DT_SITUACAO_PROGRAMA;ID_ADD_FOTO_PROGRAMA_IES;"
    "ID_ADD_FOTO_PROGRAMA;DS_CLIENTELA_QUADRIENAL_2017"
).split(";")

PROGRAMAS_2017 = (
    "AN_BASE;NM_GRANDE_AREA_CONHECIMENTO;NM_AREA_CONHECIMENTO;NM_AREA_BASICA;"
    "NM_SUBAREA_CONHECIMENTO;NM_ESPECIALIDADE;CD_AREA_AVALIACAO;NM_AREA_AVALIACAO;"
    "CD_ENTIDADE_CAPES;CD_ENTIDADE_EMEC;SG_ENTIDADE_ENSINO;NM_ENTIDADE_ENSINO;IN_REDE;"
    "SG_ENTIDADE_ENSINO_REDE;CS_STATUS_JURIDICO;DS_DEPENDENCIA_ADMINISTRATIVA;"
    "DS_ORGANIZACAO_ACADEMICA;NM_REGIAO;SG_UF_PROGRAMA;NM_MUNICIPIO_PROGRAMA_IES;"
    "NM_MODALIDADE_PROGRAMA;CD_PROGRAMA_IES;NM_PROGRAMA_IES;NM_PROGRAMA_IDIOMA;"
    "NM_GRAU_PROGRAMA;CD_CONCEITO_PROGRAMA;AN_INICIO_PROGRAMA;AN_INICIO_CURSO;"
    "DS_SITUACAO_PROGRAMA;DT_SITUACAO_PROGRAMA;ID_ADD_FOTO_PROGRAMA_IES;"
    "ID_ADD_FOTO_PROGRAMA"
).split(";")

TESES_A = (
    "AnoBase;CodigoPrograma;Regiao;Uf;SiglaIes;NomeIes;NomePrograma;GrandeAreaCodigo;"
    "GrandeAreaDescricao;AreaConhecimentoCodigo;AreaConhecimento;AreaAvaliacao;"
    "DocumentoDiscente;Autor;TituloTese;Nivel;DataDefesa;PalavrasChave;Volume;"
    "NumeroPaginas;BibliotecaDepositaria;Idioma;ResumoTese;LinhaPesquisa;"
    "URLTextoCompleto;DocumentoOrientador_1;Orientador_1;DocumentoOrientador_2;"
    "Orientador_2;DocumentoOrientador_3;Orientador_3;DocumentoOrientador_4;"
    "Orientador_4;DocumentoCoOrientador_1;CoOrientador_1;DocumentoCoOrientador_2;"
    "CoOrientador_2;DocumentoCoOrientador_3;CoOrientador_3;DocumentoCoOrientador_4;"
    "CoOrientador_4"
).split(";")

_TESES_BC = (
    "AN_BASE;CD_PROGRAMA;NM_PROGRAMA;{ies}SG_ENTIDADE_ENSINO;NM_ENTIDADE_ENSINO;"
    "ID_ADD_PRODUCAO_INTELECTUAL;ID_PRODUCAO_INTELECTUAL;NM_PRODUCAO;"
    "ID_SUBTIPO_PRODUCAO;NM_SUBTIPO_PRODUCAO;ID_AREA_CONCENTRACAO;"
    "NM_AREA_CONCENTRACAO;ID_LINHA_PESQUISA;NM_LINHA_PESQUISA;ID_PROJETO;NM_PROJETO;"
    "DH_INICIO_AREA_CONC;DH_FIM_AREA_CONC;DH_INICIO_LINHA;DH_FIM_LINHA;DT_TITULACAO;"
    "DS_PALAVRA_CHAVE;DS_ABSTRACT;DS_KEYWORD;IN_TRABALHO_MESMA_AREA;NM_TP_VINCULO;"
    "IN_ORIENT_PARTICIPOU_BANCA;DS_BIBLIOTECA_DEPOSITARIA;ID_TP_EXPECTATIVA_ATUACAO;"
    "NM_EXPECTATIVA_ATUACAO;ID_PESSOA_DISCENTE;NM_DISCENTE;DT_MATRICULA;"
    "ID_GRAU_ACADEMICO;NM_GRAU_ACADEMICO;NM_ORIENTADOR;DS_CATEGORIA_ORIENTADOR;"
    "NM_CATEGORIA_DOCENTE;NM_REGIAO;SG_UF_IES;NM_UF_IES;CD_GRANDE_AREA_CONHECIMENTO;"
    "NM_GRANDE_AREA_CONHECIMENTO;CD_AREA_CONHECIMENTO;NM_AREA_CONHECIMENTO;"
    "CD_SUBAREA_CONHECIMENTO;NM_SUBAREA_CONHECIMENTO;CD_ESPECIALIDADE;"
    "NM_ESPECIALIDADE;NM_AREA_AVALIACAO;NR_VOLUME;NR_PAGINAS;NM_IDIOMA;DS_RESUMO;"
    "DS_URL_TEXTO_COMPLETO;ID_PESSOA_ORIENTADOR{vinculo}"
)
TESES_B = _TESES_BC.format(ies="", vinculo="").split(";")
TESES_C = _TESES_BC.format(
    ies="CD_ENTIDADE_CAPES;",
    vinculo=";IN_TCC_COM_VINCULO_PRODUCAO;ID_ADD_PRODUCAO_VINCULO_CT",
).split(";")


# Bolsistas da UAB: quatro layouts. Dados sintéticos: nenhum nome, CPF ou instituição
# real (o CPF segue a máscara da fonte, com zeros nos dígitos).
BOLSISTAS_2013 = (
    "NM_BOLSISTA;CPF_BOLSISTA;NM_ENTIDADE_ENSINO;ME_REFERENCIA;AN_REFERENCIA;"
    "SG_DIRETORIA;SG_SISTEMA_ORIGEM;CD_MODALIDADE_SGB;DS_MODALIDADE_PAGAMENTO;"
    "CD_MOEDA;VL_BOLSISTA_PAGAMENTO"
).split(";")
BOLSISTAS_2017 = (
    "NM_BOLSISTA;CPF_BOLSISTA;NM_ENTIDADE_ENSINO;SG_ENTIDADE_ENSINO;ME_REFERENCIA;"
    "AN_REFERENCIA;SG_DIRETORIA;SG_SISTEMA_ORIGEM;CD_MODALIDADE_SGB;"
    "DS_MODALIDADE_PAGAMENTO;CD_MOEDA;VL_BOLSISTA_PAGAMENTO"
).split(";")
BOLSISTAS_2021 = [
    "NR_CPF_BOLSISTA" if h == "CPF_BOLSISTA" else h for h in BOLSISTAS_2017
]
BOLSISTAS_2024 = (
    "SG_PROGRAMA;SG_NIVEL;NM_NIVEL;AN_REFERENCIA;ME_REFERENCIA;NM_BOLSISTA;"
    "SG_ENTIDADE_ENSINO;NM_ENTIDADE_ENSINO;SG_DIRETORIA;SG_UF;AN_INICIO_BOLSA;"
    "ME_INICIO_BOLSA;AN_FIM_BOLSA;ME_FIM_BOLSA;NR_DOCUMENTO_BOLSISTA;SG_SISTEMA_ORIGEM;"
    "CD_MODALIDADE_SGB;DS_MODALIDADE_PAGAMENTO;CD_MOEDA;VL_BOLSISTA_PAGAMENTO"
).split(";")
# ProEB: um só layout, de 13 colunas (sem UF, diretoria, sistema, modalidade e moeda).
BOLSISTAS_PROEB = (
    "SG_PROGRAMA;NM_ENTIDADE_ENSINO;SG_ENTIDADE_ENSINO;NM_BOLSISTA;"
    "NR_DOCUMENTO_BOLSISTA;NM_NIVEL;AN_REFERENCIA;ME_REFERENCIA;AN_INICIO_BOLSA;"
    "ME_INICIO_BOLSA;AN_FIM_BOLSA;ME_FIM_BOLSA;VL_BOLSISTA_PAGAMENTO"
).split(";")
_BOLSISTA = {
    "NM_BOLSISTA": "PESSOA FICTICIA 1",
    "NM_ENTIDADE_ENSINO": "UNIVERSIDADE FICTICIA DO EXEMPLO",
    "SG_ENTIDADE_ENSINO": "UFIC",
    "SG_DIRETORIA": "DED",
    "SG_SISTEMA_ORIGEM": "SGB",
    "CD_MOEDA": "R$",
}

# Contratos da CAPES: oito colunas em todas as edições, nove (com CD_MOEDA) em 2021 e
# 2022. O que muda de uma edição para outra é a forma dos valores.
CONTRATOS = (
    "NR_CNPJ;NM_EMPRESA;NR_CONTRATO;AN_INICIO_VIGENCIA;AN_FIM_VIGENCIA;AN_CONTRATO;"
    "VL_CONTRATO;TP_CONTRATO"
).split(";")
CONTRATOS_2021 = [
    *CONTRATOS[:6],
    "CD_MOEDA",
    *CONTRATOS[6:],
]
_EMPRESA = {
    "NR_CNPJ": "00.000.000/0001-00",
    "NM_EMPRESA": "EMPRESA FICTICIA DO EXEMPLO LTDA",
    "NR_CONTRATO": "01/2013",
}

# Licitações da CAPES: um só layout (nove colunas) nas duas edições publicadas.
LICITACOES = (
    "DT_PUBLICACAO;ID_CONTRATACAO_PNCP;ST_INFORMACAO;OG_CONTRATACAO;UG;MD_LICITACAO;"
    "VL_ESTIMADO;VL_TOTAL;ST_COMPRA"
).split(";")


# Ofertas de cursos da UAB por polo: quatro layouts (23, 26, 26 e 33 colunas). Dados
# sintéticos: instituição, curso, polo e contato inventados, e-mail em exemplo.invalid.
_OFERTAS_A = (
    "AN_INICIO_OFERTA;NM_REGIAO;SG_UF;NM_IES;DS_TIPO_CURSO;NM_CURSO;NM_SITUACAO_OFERTA;"
    "ID_POLO;SG_REGIAO_POLO;SG_UF_POLO;NM_SITUACAO_POLO;NM_POLO;NM_MUNICIPIO_POLO;"
    "QT_CADASTRADOS;QT_CURSANDO;QT_DESVINCULADO;QT_FALECIDO;QT_FORMADO;QT_TRANCADO;"
    "QT_DESISTENTE;QT_RETIDO_TCC;QT_TRANSFERIDO;QT_NAO_CONCLUINTE"
).split(";")
OFERTAS_2013 = _OFERTAS_A
OFERTAS_2017 = [
    *_OFERTAS_A[:3],
    "SG_INSTITUICAO_ENSINO",
    *_OFERTAS_A[3:6],
    "ST_FORMACAO_PROFESSORES",
    *_OFERTAS_A[6:],
    "QT_MATRICULA_CANCELADA",
]
OFERTAS_2024 = (
    "AN_INICIO_OFERTA;NM_REGIAO;SG_UF;SG_INSTITUICAO_ENSINO;NM_IES;DS_TIPO_CURSO;"
    "NM_CURSO;ST_FORMACAO_PROFESSORES;NM_SITUACAO_OFERTA;ID_POLO;SG_REGIAO_POLO;"
    "SG_UF_POLO;NM_SITUACAO_POLO;NM_POLO;NM_MUNICIPIO_POLO;DS_ENDERECO_POLO;"
    "NR_ENDERECO_POLO;NM_BAIRRO_POLO;NR_DDD_POLO;NR_TELEFONE_POLO;DS_EMAIL_POLO;"
    "QT_INGRESSANTES;QT_MATRICULADOS;QT_DESVINCULADO;QT_DESISTENTE;QT_FALECIDO;"
    "QT_FORMADOS;QT_TRANCADOS;QT_RETIDOS_TCC;QT_TRANSFERIDO;QT_NAO_CONCLUINTE;"
    "QT_MATRICULA_CANCELADA;QT_NAO_MATRICULADO_SEMESTRE"
).split(";")
_OFERTA = {
    "NM_REGIAO": "Sul",
    "SG_UF": "ZZ",
    "SG_INSTITUICAO_ENSINO": "UFIC",
    "NM_IES": "UNIVERSIDADE FICTICIA DO EXEMPLO",
    "DS_TIPO_CURSO": "Licenciatura",
    "NM_CURSO": "PEDAGOGIA FICTICIA",
    "NM_SITUACAO_OFERTA": "Concluída",
    "ID_POLO": "0007",
    "SG_REGIAO_POLO": "S",
    "SG_UF_POLO": "ZZ",
    "NM_SITUACAO_POLO": "Ativo",
    "NM_POLO": "CIDADE FICTICIA-ZZ CENTRO",
    "NM_MUNICIPIO_POLO": "Cidade Ficticia",
    "QT_DESVINCULADO": "2",
    "QT_FALECIDO": "0",
    "QT_TRANSFERIDO": "1",
    "QT_NAO_CONCLUINTE": "3",
}


@dataclass(frozen=True)
class Case:
    """A synthetic raw CSV with the real header of one era and one dataset."""

    key: str
    dataset_id: str
    file_name: str
    header: list[str]
    values: dict[str, str]
    schema: dict[str, str]  # coluna -> tipo Arrow, só as que o teste confere
    first_row: dict[str, object]
    nulls: tuple[str, ...]  # colunas de outra era: não gravadas, em missing_columns

    def row(self, **over: str) -> str:
        data = {**self.values, **over}
        return ";".join(data.get(h, "") for h in self.header)

    @property
    def csv(self) -> str:
        return "\n".join((";".join(self.header), self.row(), self.row())) + "\n"


CASES = (
    Case(
        key="cursos",
        dataset_id="cursos",
        file_name="cursos_2013@20261101.csv",
        header=CURSOS,
        values={
            "AN_BASE": "2013",
            "NM_GRANDE_AREA_CONHECIMENTO": "CIÊNCIAS DA SAÚDE",
            "CD_AREA_AVALIACAO": "07",
            "CD_ENTIDADE_CAPES": "33132011",
            "CD_ENTIDADE_EMEC": "NI",
            "SG_ENTIDADE_ENSINO": "UFRJ",
            "SG_UF_PROGRAMA": "RJ",
            "CD_PROGRAMA_IES": "33004064077P2",
            "CD_CURSO_PPG": "33004064077D3",
            "NM_GRAU_CURSO": "DOUTORADO",
            "CD_CONCEITO_CURSO": "A",
            "AN_INICIO_PREVISTO": "9999",
            "DT_SITUACAO_CURSO": "18SEP2012:00:00:00",
            "ID_ADD_FOTO_PROGRAMA_IES": "115547",
        },
        schema={
            "ano_base": "int32",
            "codigo_area_avaliacao": "string",
            "codigo_ies": "string",
            "codigo_ies_emec": "string",
            "sigla_uf": "string",
            "codigo_curso": "string",
            "conceito_curso": "string",
            "ano_inicio_previsto": "int32",
            "data_hora_situacao_curso": "timestamp[us]",
        },
        first_row={
            "ano_base": 2013,
            "codigo_area_avaliacao": "07",  # zero à esquerda
            "codigo_ies": "33132011",
            "codigo_ies_emec": "NI",
            "conceito_curso": "A",
            "ano_inicio_previsto": None,  # 9999 é sentinela
            "data_hora_situacao_curso": datetime(2012, 9, 18),
        },
        nulls=(),
    ),
    Case(
        key="programas_2013",
        dataset_id="programas",
        file_name="programas_2013@20261101.csv",
        header=PROGRAMAS_2013,
        values={
            "AN_BASE": "2013",
            "CD_AREA_AVALIACAO": "04",
            "CD_PROGRAMA_IES": "33004064077P2",
            "IN_REDE": "SIM",
            "ANO_INICIO_PROGRAMA": "2006",
            "AN_INICIO_CURSO": "1988/1993",
            "DS_CLIENTELA_QUADRIENAL_2017": "AVALIAÇÃO",
        },
        schema={
            "ano_base": "int32",
            "em_rede": "bool",
            "ano_inicio_programa": "int32",
            "anos_inicio_cursos": "string",
            "clientela_quadrienal_2017": "string",
        },
        first_row={
            "ano_base": 2013,
            "codigo_area_avaliacao": "04",
            "em_rede": True,
            "ano_inicio_programa": 2006,
            "anos_inicio_cursos": "1988/1993",
        },
        nulls=("nome_area_basica",),
    ),
    Case(
        key="programas_2017",
        dataset_id="programas",
        file_name="programas_2017@20261101.csv",
        header=PROGRAMAS_2017,
        values={
            "AN_BASE": "2017",
            "IN_REDE": "NÃO",
            "NM_AREA_BASICA": "TECNOLOGIA QUÍMICA",
            "AN_INICIO_PROGRAMA": "1997",
            "AN_INICIO_CURSO": "1996",
            "SG_ENTIDADE_ENSINO_REDE": '"UFRPE;UFRN;UFC"',  # entre aspas: tem ;
        },
        schema={
            "ano_inicio_programa": "int32",
            "em_rede": "bool",
            "nome_area_basica": "string",
        },
        first_row={
            "em_rede": False,
            "ano_inicio_programa": 1997,
            "nome_area_basica": "TECNOLOGIA QUÍMICA",
            "sigla_ies_rede": "UFRPE;UFRN;UFC",
        },
        nulls=("clientela_quadrienal_2017",),
    ),
    Case(
        key="teses_a",
        dataset_id="teses",
        file_name="teses_1987@20261101.csv",
        header=TESES_A,
        values={
            "AnoBase": "1987",
            "CodigoPrograma": "31005012012P1",
            "Uf": "MG",
            "DocumentoDiscente": "042*****104",
            "Autor": "LUIZ OLIVEIRA DE FARIA",
            "Nivel": "Mestrado",
            "DataDefesa": "01/09/1986",
            "Volume": "-1",
            "NumeroPaginas": "150",
            "DocumentoOrientador_1": "(009*****068)",
            "Orientador_1": "OLMAR GUTERRES DA SILVEIRA",
        },
        schema={
            "ano_base": "int32",
            "codigo_programa": "string",
            "sigla_uf": "string",
            "cpf_discente": "string",
            "nome_discente": "string",
            "nome_grau_academico": "string",
            "data_hora_defesa": "timestamp[us]",
            "volume": "string",
            "quantidade_paginas": "int64",
            "nome_orientador_1": "string",
        },
        first_row={
            "ano_base": 1987,
            "codigo_programa": "31005012012P1",
            "sigla_uf": "MG",
            "cpf_discente": "042*****104",
            "nome_grau_academico": "Mestrado",
            "data_hora_defesa": datetime(1986, 9, 1),
            "volume": None,  # -1 é sentinela
            "quantidade_paginas": 150,
            "cpf_orientador_1": "(009*****068)",
            "nome_orientador_1": "OLMAR GUTERRES DA SILVEIRA",
        },
        nulls=("nome_uf", "resumo_ingles", "codigo_ies", "codigo_pessoa_discente"),
    ),
    Case(
        key="teses_b",
        dataset_id="teses",
        file_name="teses_2013@20261101.csv",
        header=TESES_B,
        values={
            "AN_BASE": "2013",
            "CD_PROGRAMA": "42001013071P3",
            "ID_ADD_PRODUCAO_INTELECTUAL": "16174695",
            "DT_TITULACAO": "04/06/2013 00:00:00",
            "DH_INICIO_AREA_CONC": "01/01/2003 00:00:00",
            "DH_FIM_AREA_CONC": "20/10/2013 01:00:00",
            "DT_MATRICULA": "17/02/2009 00:00:00",
            "IN_TRABALHO_MESMA_AREA": "1",
            "IN_ORIENT_PARTICIPOU_BANCA": "0",
            "ID_PESSOA_DISCENTE": "439596",
            "NM_DISCENTE": "CARMEN JANETE REKOVVSKY",
            "NM_ORIENTADOR": "ABEL AUGUSTO CONCEICAO",
            "SG_UF_IES": "RJ",
            "CD_SUBAREA_CONHECIMENTO": "NA",
            "NR_VOLUME": "F814c",
            "NR_PAGINAS": "9999999999",
            "DS_ABSTRACT": "IN A CURRENT BUSINESS ENVIRONMENT",
            "DS_RESUMO": "NO AMBIENTE EMPRESARIAL ATUAL",
        },
        schema={
            "ano_base": "int32",
            "codigo_add_producao_intelectual": "string",
            "atua_na_mesma_area": "bool",
            "orientador_participou_banca": "bool",
            "codigo_pessoa_discente": "string",
            "volume": "string",
            "quantidade_paginas": "int64",
            "data_hora_defesa": "timestamp[us]",
            "data_hora_inicio_area_concentracao": "timestamp[us]",
            "data_hora_fim_area_concentracao": "timestamp[us]",
            "data_matricula": "date32[day]",
            "resumo_ingles": "string",
        },
        first_row={
            "ano_base": 2013,
            "codigo_add_producao_intelectual": "16174695",
            "data_hora_defesa": datetime(2013, 6, 4),
            "data_hora_inicio_area_concentracao": datetime(2003, 1, 1),
            "data_hora_fim_area_concentracao": datetime(2013, 10, 20, 1),
            "data_matricula": date(2009, 2, 17),
            "atua_na_mesma_area": True,
            "orientador_participou_banca": False,
            "nome_discente": "CARMEN JANETE REKOVVSKY",
            "nome_orientador_1": "ABEL AUGUSTO CONCEICAO",
            "sigla_uf": "RJ",
            "codigo_subarea_conhecimento": "NA",
            "volume": "F814c",
            "quantidade_paginas": 9999999999,  # valor absurdo da fonte, mantido
            "resumo": "NO AMBIENTE EMPRESARIAL ATUAL",
            "resumo_ingles": "IN A CURRENT BUSINESS ENVIRONMENT",
        },
        nulls=("cpf_discente", "codigo_ies", "possui_vinculo_producao"),
    ),
    Case(
        key="teses_c",
        dataset_id="teses",
        file_name="teses_2018@20261101.csv",
        header=TESES_C,
        values={
            "AN_BASE": "2018",
            "CD_ENTIDADE_CAPES": "33004153",
            "DT_TITULACAO": "09DEC2018:00:00:00",
            "DH_INICIO_AREA_CONC": "19JAN2016:11:38:47",
            "DT_MATRICULA": "18APR2022:00:00:00",
            "IN_TRABALHO_MESMA_AREA": "0",
            "IN_ORIENT_PARTICIPOU_BANCA": "1",
            "IN_TCC_COM_VINCULO_PRODUCAO": "SIM",
            "ID_ADD_PRODUCAO_VINCULO_CT": "27406169 | 27406170",
            "NR_PAGINAS": "-1",
        },
        schema={
            "codigo_ies": "string",
            "possui_vinculo_producao": "bool",
            "codigos_add_producao_vinculo": "string",
            "quantidade_paginas": "int64",
        },
        first_row={
            "codigo_ies": "33004153",
            "data_hora_defesa": datetime(2018, 12, 9),
            "data_hora_inicio_area_concentracao": datetime(2016, 1, 19, 11, 38, 47),
            "data_matricula": date(2022, 4, 18),
            "possui_vinculo_producao": True,
            "codigos_add_producao_vinculo": "27406169 | 27406170",
            "atua_na_mesma_area": False,
            "orientador_participou_banca": True,
            "quantidade_paginas": None,  # -1 é sentinela
        },
        nulls=("cpf_discente",),
    ),
    Case(
        key="bolsistas-uab_2013",
        dataset_id="bolsistas-uab",
        file_name="bolsistas-uab_2013@20211210.csv",
        header=BOLSISTAS_2013,
        values={
            **_BOLSISTA,
            "CPF_BOLSISTA": "***.000.000-**",
            "ME_REFERENCIA": "03",
            "AN_REFERENCIA": "2013",
            "CD_MODALIDADE_SGB": "6",
            "DS_MODALIDADE_PAGAMENTO": "TUTOR",
            "VL_BOLSISTA_PAGAMENTO": "765",
        },
        schema={
            "mes": "int32",
            "cpf_bolsista": "string",
            "codigo_modalidade_sgb": "string",
            "valor_pagamento": "decimal128(18, 2)",
        },
        first_row={
            "mes": 3,  # "03" vira inteiro
            "nome_bolsista": "PESSOA FICTICIA 1",
            "cpf_bolsista": "***.000.000-**",
            "codigo_modalidade_sgb": "6",
            "valor_pagamento": Decimal("765.00"),
        },
        nulls=("sigla_ies", "sigla_uf", "ano_inicio_bolsa", "sigla_programa"),
    ),
    Case(
        key="bolsistas-uab_2017",
        dataset_id="bolsistas-uab",
        file_name="bolsistas-uab_2017@20211020.csv",
        header=BOLSISTAS_2017,
        values={
            **_BOLSISTA,
            "CPF_BOLSISTA": "***.000.000-**",
            "ME_REFERENCIA": "12",
            "AN_REFERENCIA": "2017",
            "CD_MODALIDADE_SGB": "253",
            "DS_MODALIDADE_PAGAMENTO": "TUTOR A DISTÂNCIA",
            "VL_BOLSISTA_PAGAMENTO": "1100",
        },
        schema={"mes": "int32", "sigla_ies": "string"},
        first_row={
            "mes": 12,
            "sigla_ies": "UFIC",
            "modalidade_pagamento": "TUTOR A DISTÂNCIA",  # acento em Windows-1252
            "valor_pagamento": Decimal("1100.00"),
        },
        nulls=("sigla_uf", "nome_nivel"),
    ),
    Case(
        key="bolsistas-uab_2021",
        dataset_id="bolsistas-uab",
        file_name="bolsistas-uab_2021@20230706.csv",
        header=BOLSISTAS_2021,
        values={
            **_BOLSISTA,
            "NR_CPF_BOLSISTA": "***.000.000-**",
            "ME_REFERENCIA": "3",  # sem zero à esquerda, como em 2021 e 2022
            "AN_REFERENCIA": "2021",
            "CD_MODALIDADE_SGB": "86",
            "DS_MODALIDADE_PAGAMENTO": "PROFESSOR FORMADOR I",
            "VL_BOLSISTA_PAGAMENTO": "1300",
        },
        schema={"mes": "int32", "cpf_bolsista": "string"},
        first_row={
            "mes": 3,
            "cpf_bolsista": "***.000.000-**",  # NR_CPF_BOLSISTA é sinônimo
            "valor_pagamento": Decimal("1300.00"),
        },
        nulls=("sigla_programa", "ano_fim_bolsa"),
    ),
    Case(
        key="bolsistas-uab_2024",
        dataset_id="bolsistas-uab",
        file_name="bolsistas-uab_2024@20251001.csv",
        header=BOLSISTAS_2024,
        values={
            **_BOLSISTA,
            "SG_PROGRAMA": "UAB",
            "SG_NIVEL": "LICENCIATURA",
            "NM_NIVEL": "TUTOR",
            "AN_REFERENCIA": "2024",
            "ME_REFERENCIA": "11",
            "SG_UF": "ZZ",
            "AN_INICIO_BOLSA": "2022",
            "ME_INICIO_BOLSA": "04",
            "AN_FIM_BOLSA": "2026",
            "ME_FIM_BOLSA": "09",
            "NR_DOCUMENTO_BOLSISTA": "***.000.000-**",
            "CD_MODALIDADE_SGB": "6",
            "DS_MODALIDADE_PAGAMENTO": "TUTOR A DISTÂNCIA",
            "VL_BOLSISTA_PAGAMENTO": "2100.0000",
        },
        schema={
            "ano_inicio_bolsa": "int32",
            "mes_fim_bolsa": "int32",
            "sigla_programa": "string",
            "valor_pagamento": "decimal128(18, 2)",
        },
        first_row={
            "mes": 11,
            "sigla_programa": "UAB",
            "sigla_nivel": "LICENCIATURA",
            "sigla_uf": "ZZ",
            "ano_inicio_bolsa": 2022,
            "mes_inicio_bolsa": 4,
            "ano_fim_bolsa": 2026,
            "mes_fim_bolsa": 9,
            "cpf_bolsista": "***.000.000-**",
            "valor_pagamento": Decimal("2100.00"),  # quatro casas na fonte
        },
        nulls=(),
    ),
    Case(
        key="bolsistas-proeb_2025",
        dataset_id="bolsistas-proeb",
        file_name="bolsistas-proeb_2025@20261012.csv",
        header=BOLSISTAS_PROEB,
        values={
            "SG_PROGRAMA": "PROFEXEMPLO",
            "NM_ENTIDADE_ENSINO": "UNIVERSIDADE FICTICIA DO EXEMPLO",
            "SG_ENTIDADE_ENSINO": "UFIC",
            "NM_BOLSISTA": "PESSOA FICTICIA 1",
            "NR_DOCUMENTO_BOLSISTA": "***.000.000-**",
            "NM_NIVEL": "MESTRADO PROFISSIONAL",
            "AN_REFERENCIA": "2025",
            "ME_REFERENCIA": "01",
            "AN_INICIO_BOLSA": "2024",
            "ME_INICIO_BOLSA": "03",
            "AN_FIM_BOLSA": "2026",
            "ME_FIM_BOLSA": "02",
            "VL_BOLSISTA_PAGAMENTO": "2100.0000",
        },
        schema={
            "mes": "int32",
            "ano_inicio_bolsa": "int32",
            "sigla_programa": "string",
            "valor_pagamento": "decimal128(18, 2)",
        },
        first_row={
            "mes": 1,  # "01" vira inteiro
            "sigla_programa": "PROFEXEMPLO",
            "nome_bolsista": "PESSOA FICTICIA 1",
            "cpf_bolsista": "***.000.000-**",
            "ano_inicio_bolsa": 2024,
            "mes_fim_bolsa": 2,
            "valor_pagamento": Decimal("2100.00"),  # quatro casas na fonte
        },
        nulls=(),
    ),
    Case(
        key="ofertas-uab_2013",
        dataset_id="ofertas-uab",
        file_name="ofertas-uab_2013@20190923.csv",
        header=OFERTAS_2013,
        values={
            **_OFERTA,
            "AN_INICIO_OFERTA": "2013",
            "QT_CADASTRADOS": "40",
            "QT_CURSANDO": "0",
            "QT_FORMADO": "30",
            "QT_TRANCADO": "1",
            "QT_DESISTENTE": "3",
            "QT_RETIDO_TCC": "0",
        },
        schema={
            "ano_inicio_oferta": "int32",
            "codigo_polo": "string",
            "quantidade_cadastrados": "int64",
        },
        first_row={
            "ano_inicio_oferta": 2013,
            "nome_regiao_ies": "Sul",
            "codigo_polo": "0007",  # código, não número: o zero à esquerda fica
            "situacao_oferta": "Concluída",
            "quantidade_cadastrados": 40,
            "quantidade_formados": 30,
        },
        nulls=(
            "sigla_ies",
            "formacao_professores",
            "email_polo",
            "quantidade_ingressantes",
        ),
    ),
    Case(
        key="ofertas-uab_2017",
        dataset_id="ofertas-uab",
        file_name="ofertas-uab_2017@20210514.csv",
        header=OFERTAS_2017,
        values={
            **_OFERTA,
            "AN_INICIO_OFERTA": "2017",
            "ST_FORMACAO_PROFESSORES": "NÃO",
            "QT_CADASTRADOS": "40",
            "QT_CURSANDO": "10",
            "QT_FORMADO": "20",
            "QT_TRANCADO": "1",
            "QT_DESISTENTE": "3",
            "QT_RETIDO_TCC": "0",
            "QT_MATRICULA_CANCELADA": "1",
        },
        schema={
            "formacao_professores": "bool",
            "quantidade_cursando": "int64",
            "quantidade_matriculas_canceladas": "int64",
        },
        first_row={
            "sigla_ies": "UFIC",
            "formacao_professores": False,  # SIM e NÃO viram lógico
            "quantidade_cursando": 10,
            "quantidade_matriculas_canceladas": 1,
        },
        nulls=("endereco_polo", "quantidade_matriculados"),
    ),
    Case(
        key="ofertas-uab_2024",
        dataset_id="ofertas-uab",
        file_name="ofertas-uab_2024@20251016.csv",
        header=OFERTAS_2024,
        values={
            **_OFERTA,
            "AN_INICIO_OFERTA": "2024",
            "ST_FORMACAO_PROFESSORES": "S",  # S e N de 2024 em diante
            "DS_ENDERECO_POLO": "RUA FICTICIA",
            "NR_ENDERECO_POLO": "S/N",
            "NM_BAIRRO_POLO": "CENTRO",
            "NR_DDD_POLO": "00",
            "NR_TELEFONE_POLO": "00000000",
            "DS_EMAIL_POLO": "polo@exemplo.invalid",
            "QT_INGRESSANTES": "50",
            "QT_MATRICULADOS": "",
            "QT_DESISTENTE": "4",
            "QT_FORMADOS": "30",
            "QT_TRANCADOS": "1",
            "QT_RETIDOS_TCC": "2",
            "QT_MATRICULA_CANCELADA": "5",
            "QT_NAO_MATRICULADO_SEMESTRE": "5",
        },
        schema={
            "formacao_professores": "bool",
            "telefone_polo": "string",
            "quantidade_ingressantes": "int64",
            "quantidade_formados": "int64",
        },
        first_row={
            "formacao_professores": True,
            "numero_endereco_polo": "S/N",
            "telefone_polo": "00000000",
            "email_polo": "polo@exemplo.invalid",
            "quantidade_ingressantes": 50,
            "quantidade_formados": 30,  # QT_FORMADOS é sinônimo de QT_FORMADO
            "quantidade_retidos_tcc": 2,
            "quantidade_nao_matriculados_semestre": 5,
        },
        nulls=("quantidade_cadastrados", "quantidade_cursando"),
    ),
    Case(
        key="contratos_2013",
        dataset_id="contratos",
        file_name="contratos_2013@20180329.csv",
        header=CONTRATOS,
        values={
            **_EMPRESA,
            "NR_CONTRATO": "00001/2013",
            "AN_INICIO_VIGENCIA": "01JAN2013",
            "AN_FIM_VIGENCIA": "31/12/2013",
            "AN_CONTRATO": "2013",
            "VL_CONTRATO": "$12,345.67",
            "TP_CONTRATO": "TERMO ADITIVO",
        },
        schema={
            "ano_contrato": "int32",
            "inicio_vigencia": "string",
            "valor_contrato": "decimal128(18, 2)",
        },
        first_row={
            "ano_contrato": 2013,
            "numero_contrato": "00001/2013",
            "inicio_vigencia": "01JAN2013",  # data ambígua em outras eras: texto
            "fim_vigencia": "31/12/2013",
            "valor_contrato": Decimal("12345.67"),  # $ e vírgula de milhar saem
            "tipo_contrato": "TERMO ADITIVO",
        },
        nulls=("moeda",),
    ),
    Case(
        key="contratos_2017",
        dataset_id="contratos",
        file_name="contratos_2017@20210519.csv",
        header=CONTRATOS,
        values={
            **_EMPRESA,
            "AN_INICIO_VIGENCIA": "1/3/2017",
            "AN_FIM_VIGENCIA": " 24/03/2018",  # com espaço antes, como na fonte
            "AN_CONTRATO": "2017",
            "VL_CONTRATO": "$1,234,567.89",
            "TP_CONTRATO": "Serviços",
        },
        schema={"fim_vigencia": "string", "valor_contrato": "decimal128(18, 2)"},
        first_row={
            "inicio_vigencia": "1/3/2017",
            "fim_vigencia": "24/03/2018",  # o espaço das pontas sai
            "valor_contrato": Decimal("1234567.89"),
            "tipo_contrato": "Serviços",
        },
        nulls=("moeda",),
    ),
    Case(
        key="contratos_2021",
        dataset_id="contratos",
        file_name="contratos_2021@20231005.csv",
        header=CONTRATOS_2021,
        values={
            **_EMPRESA,
            "NR_CNPJ": "Instituição estrangeira",
            "AN_INICIO_VIGENCIA": "2/1/2021",
            "AN_FIM_VIGENCIA": "2/1/2022",
            "AN_CONTRATO": "2021",
            "CD_MOEDA": "USD",
            "VL_CONTRATO": "1577950.4",
            "TP_CONTRATO": "Portal de Periódicos da CAPES",
        },
        schema={"moeda": "string", "valor_contrato": "decimal128(18, 2)"},
        first_row={
            "cnpj_empresa": "Instituição estrangeira",
            "moeda": "USD",
            "valor_contrato": Decimal("1577950.40"),
        },
        nulls=(),
    ),
    Case(
        key="contratos_2023",
        dataset_id="contratos",
        file_name="contratos_2023@20251007.csv",
        header=CONTRATOS,
        values={
            **_EMPRESA,
            "NR_CNPJ": "EX0000000",
            "AN_INICIO_VIGENCIA": "2023",
            "AN_FIM_VIGENCIA": "2024",
            "AN_CONTRATO": "2023",
            "VL_CONTRATO": "8615294.08",
            "TP_CONTRATO": "Administrativo",
        },
        schema={"ano_contrato": "int32", "cnpj_empresa": "string"},
        first_row={
            "cnpj_empresa": "EX0000000",
            "inicio_vigencia": "2023",  # só o ano, mas ainda texto
            "fim_vigencia": "2024",
            "valor_contrato": Decimal("8615294.08"),
        },
        nulls=("moeda",),
    ),
    Case(
        key="contratos_2025",
        dataset_id="contratos",
        file_name="contratos_2025@20261026.csv",
        header=CONTRATOS,
        values={
            **_EMPRESA,
            "AN_INICIO_VIGENCIA": "2025",
            "AN_FIM_VIGENCIA": "Indeterminado",
            "AN_CONTRATO": "2025",
            "VL_CONTRATO": " R$ 12.345,67",
            "TP_CONTRATO": "Administrativo",
        },
        schema={"valor_contrato": "decimal128(18, 2)"},
        first_row={
            "fim_vigencia": "Indeterminado",
            "valor_contrato": Decimal("12345.67"),  # formato brasileiro com R$
        },
        nulls=("moeda",),
    ),
    Case(
        key="licitacoes_2023",
        dataset_id="licitacoes",
        file_name="licitacoes_2023@20251007.csv",
        header=LICITACOES,
        values={
            "DT_PUBLICACAO": "25/01/2023",
            "ID_CONTRATACAO_PNCP": "00000000000000-1-000001/2023",
            "ST_INFORMACAO": "PNCP",
            "OG_CONTRATACAO": "CAPES",
            "UG": "154003",
            "MD_LICITACAO": "Pregao Eletronico",
            "VL_ESTIMADO": "1234.50",
            "VL_TOTAL": "1200.00",
            "ST_COMPRA": "Homologado",
        },
        schema={
            "publicacao_texto": "string",
            "codigo_uasg": "string",
            "valor_estimado": "decimal128(18, 2)",
            "valor_total": "decimal128(18, 2)",
        },
        first_row={
            "publicacao_texto": "25/01/2023",
            "codigo_contratacao_pncp": "00000000000000-1-000001/2023",
            "sistema_origem_informacao": "PNCP",
            "codigo_uasg": "154003",
            "modalidade_licitacao": "Pregao Eletronico",
            "valor_estimado": Decimal("1234.50"),
            "valor_total": Decimal("1200.00"),
        },
        nulls=(),
    ),
    Case(
        key="licitacoes_2025",
        dataset_id="licitacoes",
        file_name="licitacoes_2025@20261026.csv",
        header=LICITACOES,
        values={
            "DT_PUBLICACAO": " 05/04/2025",  # com espaço antes, como na fonte
            "ID_CONTRATACAO_PNCP": "-",  # sem registro no PNCP: nulo
            "ST_INFORMACAO": "-",
            "OG_CONTRATACAO": "CAPES",
            "UG": "154004",
            "MD_LICITACAO": "Dispensa de Licitacao",
            "VL_ESTIMADO": "10.00",
            "VL_TOTAL": "9.99",
            "ST_COMPRA": "Homologado",
        },
        schema={"codigo_contratacao_pncp": "string"},
        first_row={
            "publicacao_texto": "05/04/2025",
            "codigo_contratacao_pncp": None,
            "sistema_origem_informacao": None,
            "codigo_uasg": "154004",
            "valor_total": Decimal("9.99"),
        },
        nulls=(),
    ),
)
CASE_IDS = [c.key for c in CASES]

# Versão do contrato de cada dataset: os três primeiros nasceram tipados na versão 2;
# os que chegaram depois começam na 1.
VERSAO_DO_CONTRATO = {"teses": 2, "programas": 2, "cursos": 2}
# Colunas decimais cujo separador o contrato não fixa, porque a fonte mistura as duas
# formas na mesma coluna (o motor reconhece pela forma do número).
SEPARADOR_AUTOMATICO: set[tuple[str, str]] = {("contratos", "valor_contrato")}


def _convert(tmp_path: Path, case: Case, *, csv: str | None = None):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / case.dataset_id / case.file_name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(csv if csv is not None else case.csv, encoding="utf-8")
    result = converter.convert(raw, lake, datasets=[case.dataset_id])
    return result, lake


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


def _footer(parquet: Path) -> dict[str, str]:
    return {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }


def _nomes_do_cabecalho(dataset_id: str, header: list[str]) -> list[str]:
    """Colunas do contrato que o cabeçalho traz, na ordem do contrato.

    As que o cabeçalho não traz (de outra era) não são gravadas: ficam só em
    ``quantilica.missing_columns``.
    """
    chaves = {fold_name(h) for h in header}
    return [
        f.name
        for f in contrato(dataset_id).fields
        if any(fold_name(n) in chaves for n in f.source_names)
    ]


# --- contracts packaged with the fetcher -------------------------------------------


def test_cases_cover_every_dataset_and_era() -> None:
    assert {c.dataset_id for c in CASES} == set(DATASETS)
    assert len(CASES) == 6 + 4 + 1 + 3 + 5 + 2


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_is_packaged_and_found_by_importlib_resources(
    dataset_id: str,
) -> None:
    resource = (
        resources.files("capes_fetcher") / "contratos" / f"{dataset_id}.columns.toml"
    )
    assert resource.is_file()

    contract = contrato(dataset_id)

    assert isinstance(contract, DataContract)
    assert contract.dataset_id == dataset_id
    assert contract.version == VERSAO_DO_CONTRATO.get(dataset_id, 1)
    assert contract.conformado
    assert contract.colunas_extras == "erro"
    assert contrato(dataset_id) is contract  # cached


def test_every_packaged_contract_belongs_to_a_dataset() -> None:
    folder = resources.files("capes_fetcher") / "contratos"
    names = {
        item.name.removesuffix(".columns.toml")
        for item in folder.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert names == set(DATASETS)


def test_missing_contract_is_an_error() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_definition_names_and_descriptions(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    contract.check_definition()
    for f in contract.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.nome_na_fonte, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        # A descrição vai para os docs: frase com ponto final.
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        if f.tipo and f.tipo.startswith(("decimal", "float", "int")):
            assert f.unidade, f"{dataset_id}.{f.name} sem unidade"
        if f.tipo and f.tipo.startswith(("decimal", "float")):
            if (dataset_id, f.name) not in SEPARADOR_AUTOMATICO:
                assert f.separador_decimal in (",", "."), f"{dataset_id}.{f.name}"


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_survives_a_toml_round_trip(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    again = DataContract.from_toml(contract.to_toml())

    assert again.sha256() == contract.sha256()
    assert [f.name for f in again.fields] == [f.name for f in contract.fields]


# A tabela de sinônimos do conversor antigo (chave normalizada -> coluna do contrato).
SINONIMOS_HISTORICOS = {
    "ano_base": ["anobase", "an_base"],
    "codigo_programa": ["codigoprograma", "cd_programa"],
    "nome_programa": ["nomeprograma", "nm_programa"],
    "codigo_ies": ["codigoies", "cd_entidade_ensino", "cd_entidade_capes"],
    "nome_ies": ["nomeies", "nm_entidade_ensino"],
    "sigla_ies": ["siglaies", "sg_entidade_ensino"],
    "titulo": ["titulotese", "titulo_tese", "nm_producao", "ds_titulo"],
    "nome_discente": ["autor", "nm_autor", "nm_discente"],
    "cpf_discente": ["documentodiscente", "nr_documento_discente"],
    "nome_orientador_1": ["orientador", "orientador_1", "orientador1", "nm_orientador"],
    "nome_coorientador_1": [
        "coorientador",
        "coorientador_1",
        "coorientador1",
        "nm_coorientador",
    ],
    "resumo": ["resumotese", "ds_resumo"],
    "resumo_ingles": ["ds_abstract"],
    "palavras_chave": ["palavraschave", "ds_palavra_chave"],
    "nome_grau_academico": ["grauacademico", "nm_grau_academico", "nivel"],
    "nome_grande_area": ["grandearea", "nm_grande_area_conhecimento"],
    "nome_area_conhecimento": ["areaconhecimento", "nm_area_conhecimento"],
    "nome_area_avaliacao": ["areaavaliacao", "nm_area_avaliacao"],
    "data_hora_defesa": ["datadefesa", "dt_titulacao", "dt_defesa"],
    "url_texto_completo": [
        "urltextocompleto",
        "linktese",
        "ds_url_texto_completo",
    ],
}


def test_contract_keeps_every_historical_header_synonym() -> None:
    """Cada sinônimo da tabela do conversor antigo casa com a coluna que ele nomeava
    (o casamento ignora caixa, acento e pontuação)."""
    fields = {f.name: f for f in contrato("teses").fields}
    for name, sinonimos in SINONIMOS_HISTORICOS.items():
        aceitos = {fold_name(s) for s in fields[name].source_names}
        for sinonimo in sinonimos:
            assert fold_name(sinonimo) in aceitos, (name, sinonimo)


# --- one conversion per dataset and era --------------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_is_converted_with_names_and_types_of_the_contract(
    case: Case, tmp_path: Path
) -> None:
    result, lake = _convert(tmp_path, case)

    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    [parquet] = _parquets(lake, case.dataset_id)
    schema = pq.read_schema(parquet)
    types = {f.name: str(f.type) for f in schema}
    for name, expected in case.schema.items():
        assert types[name] == expected, name
    # Só as colunas do cabeçalho, na ordem do contrato; as outras ficam em
    # missing_columns (analytics 0.24.0), sem coluna nula.
    gravadas = _nomes_do_cabecalho(case.dataset_id, case.header)
    # A coluna do ano que se chama ``ano`` é a própria partição: o caminho a traz
    # (``ano=AAAA``) e o Parquet não a repete.
    assert schema.names == [n for n in gravadas if n != "ano"]
    faltam = json.loads(_footer(parquet).get("quantilica.missing_columns", "[]"))
    assert sorted(faltam + gravadas) == sorted(
        f.name for f in contrato(case.dataset_id).fields
    )
    for f in schema:
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        expected = tipos_logicos_esperados(f.name)
        if expected is not None:
            assert tipo_logico_de_arrow(str(f.type)) in expected, f.name
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_values_are_parsed(case: Case, tmp_path: Path) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.num_rows == 2
    first = {name: table.column(name)[0].as_py() for name in table.schema.names}
    for name, expected in case.first_row.items():
        assert first[name] == expected, name


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_columns_of_other_eras_are_omitted_and_listed_as_missing(
    case: Case, tmp_path: Path
) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    missing = json.loads(_footer(parquet).get("quantilica.missing_columns", "[]"))
    for name in case.nulls:
        assert name not in table.column_names, name
        assert name in missing, name


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_footer_records_schema_contract_and_converter(
    case: Case, tmp_path: Path
) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    meta = _footer(parquet)
    assert meta["quantilica.schema_version"] == "2"
    versao = VERSAO_DO_CONTRATO.get(case.dataset_id, 1)
    assert meta["quantilica.contract.version"] == str(versao)
    assert meta["quantilica.contract.id"] == case.dataset_id
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert meta["quantilica.dataset_id"] == case.dataset_id
    assert meta["quantilica.contract.sha256"] == contrato(case.dataset_id).sha256()
    assert "capes-fetcher" in meta["quantilica.converter"]
    descriptor = json.loads(
        (lake / SOURCE_ID / case.dataset_id / "_dataset.json").read_text()
    )
    assert descriptor["schema_version"] == 2
    assert descriptor["contract_version"] == versao
    assert descriptor["dataset_id"] == case.dataset_id
    assert descriptor["partition_keys"] == ["ano"]


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_raw_header_with_other_case_and_accents_still_matches(
    case: Case, tmp_path: Path
) -> None:
    header = ";".join(case.header).upper()
    rows = "\n".join((case.row(), case.row()))

    result, lake = _convert(tmp_path, case, csv=f"{header}\n{rows}\n")

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    assert pq.read_schema(parquet).names == [
        n for n in _nomes_do_cabecalho(case.dataset_id, case.header) if n != "ano"
    ]


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_column_the_contract_does_not_declare_fails_with_its_name(
    case: Case, tmp_path: Path
) -> None:
    header = ";".join([*case.header, "COLUNA_NOVA_DA_FONTE"])
    csv = f"{header}\n{case.row()};x\n"

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "COLUNA_NOVA_DA_FONTE" in result.errors[0]
    assert not _parquets(lake, case.dataset_id)


# --- sentinels, flags, leading zeros and cast failures -----------------------------


def test_codes_keep_leading_zeros_and_alphanumerics(tmp_path: Path) -> None:
    case = CASES[0]
    csv = case.csv.replace("33004064077D3", "00004064077D3")

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.column("codigo_curso")[0].as_py() == "00004064077D3"
    assert table.column("codigo_area_avaliacao")[0].as_py() == "07"


def test_year_sentinel_and_negative_counts_become_null(tmp_path: Path) -> None:
    case = CASES[3]  # teses, layout de 1987 a 2012
    csv = case.csv.replace(";-1;150;", ";3;-1;")

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, case.dataset_id)
    row = pq.read_table(parquet).to_pylist()[0]
    assert row["volume"] == "3"
    assert row["quantidade_paginas"] is None


def test_values_that_do_not_parse_fail_with_column_and_examples(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    csv = case.csv.replace("2013;CIÊNCIAS", "2013;CIÊNCIAS").replace(";9999;", ";abc;")

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    [erro] = result.errors
    assert "ano_inicio_previsto" in erro
    assert "abc" in erro
    assert not _parquets(lake, case.dataset_id)


def test_year_without_value_goes_to_the_quarantine_partition(tmp_path: Path) -> None:
    case = CASES[0]
    csv = "\n".join((";".join(case.header), case.row(), case.row(AN_BASE="")))

    result, lake = _convert(tmp_path, case, csv=csv + "\n")

    assert result.errors == []
    parts = sorted(
        p.name for p in (lake / SOURCE_ID / "cursos").iterdir() if p.is_dir()
    )
    assert parts == ["ano=2013", "ano=__HIVE_DEFAULT_PARTITION__"]
    quarantine = next((lake / SOURCE_ID / "cursos").glob("ano=__HIVE*/*.parquet"))
    assert pq.read_schema(quarantine).field("ano_base").type == pa.int32()
    assert pl.read_parquet(quarantine)["ano_base"][0] is None


def test_every_synonym_header_reaches_the_same_column(tmp_path: Path) -> None:
    """Os sinônimos históricos de teses (título, autor, orientador...) caem na mesma
    coluna do contrato, qualquer que seja a era do cabeçalho."""
    raw = tmp_path / "raw" / "teses"
    raw.mkdir(parents=True)
    variants = {
        "teses_2001@20261101.csv": "AnoBase;TituloTese;Autor;Orientador_1;DataDefesa",
        "teses_2002@20261101.csv": "AN_BASE;NM_PRODUCAO;NM_DISCENTE;NM_ORIENTADOR;"
        "DT_TITULACAO",
        "teses_2003@20261101.csv": "an_base;ds_titulo;nm_autor;orientador;dt_defesa",
        "teses_2004@20261101.csv": "AN_BASE;Titulo_Tese;NM_AUTOR;Orientador1;"
        "DataDefesa",
    }
    for name, header in variants.items():
        ano = name.split("_")[1][:4]
        (raw / name).write_text(f"{header}\n{ano};T;A;O;01/01/2000\n", "utf-8")

    result = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert result.errors == []
    assert result.converted == 4
    for ano in ("2001", "2002", "2003", "2004"):
        [parquet] = (tmp_path / "lake" / "capes" / "teses" / f"ano={ano}").glob(
            "*.parquet"
        )
        row = pq.read_table(parquet).to_pylist()[0]
        assert (row["titulo"], row["nome_discente"], row["nome_orientador_1"]) == (
            "T",
            "A",
            "O",
        )
        assert row["data_hora_defesa"] == datetime(2000, 1, 1)


# --- one column per concept across eras ----------------------------------------

# conceito -> (cabeçalho do layout A, do layout B/C, valor de A, valor de B/C)
UNIFICADAS = {
    "nome_regiao": ("Regiao", "NM_REGIAO", "SUDESTE", "SUL"),
    "sigla_uf": ("Uf", "SG_UF_IES", "MG", "RS"),
    "codigo_grande_area": (
        "GrandeAreaCodigo",
        "CD_GRANDE_AREA_CONHECIMENTO",
        "70000000",
        "40000001",
    ),
    "nome_grande_area": (
        "GrandeAreaDescricao",
        "NM_GRANDE_AREA_CONHECIMENTO",
        "CIÊNCIAS HUMANAS",
        "ENGENHARIAS",
    ),
    "codigo_area_conhecimento": (
        "AreaConhecimentoCodigo",
        "CD_AREA_CONHECIMENTO",
        "40205002",
        "50503022",
    ),
    "nome_linha_pesquisa": (
        "LinhaPesquisa",
        "NM_LINHA_PESQUISA",
        "ANTROPOLOGIA",
        "FÍSICA",
    ),
    "descricao_biblioteca_depositaria": (
        "BibliotecaDepositaria",
        "DS_BIBLIOTECA_DEPOSITARIA",
        "UMESP",
        "CFC",
    ),
    "nome_idioma": ("Idioma", "NM_IDIOMA", "Português", "INGLES"),
    "url_texto_completo": (
        "URLTextoCompleto",
        "DS_URL_TEXTO_COMPLETO",
        "http://a",
        "http://b",
    ),
    "volume": ("Volume", "NR_VOLUME", "2", "XI"),
    "quantidade_paginas": ("NumeroPaginas", "NR_PAGINAS", "150", "9999999999"),
}


def test_layouts_of_different_eras_fill_the_same_column(tmp_path: Path) -> None:
    """Um conceito é uma só coluna, com o cabeçalho de qualquer era."""
    raw = tmp_path / "raw" / "teses"
    raw.mkdir(parents=True)
    antigas = [v[0] for v in UNIFICADAS.values()]
    novas = [v[1] for v in UNIFICADAS.values()]
    (raw / "teses_2000@20261101.csv").write_text(
        ";".join(["AnoBase", *antigas])
        + "\n"
        + ";".join(["2000", *(v[2] for v in UNIFICADAS.values())])
        + "\n",
        "utf-8",
    )
    (raw / "teses_2015@20261101.csv").write_text(
        ";".join(["AN_BASE", *novas])
        + "\n"
        + ";".join(["2015", *(v[3] for v in UNIFICADAS.values())])
        + "\n",
        "utf-8",
    )

    result = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert result.errors == []
    assert result.converted == 2
    rows = {}
    for ano in ("2000", "2015"):
        [parquet] = (tmp_path / "lake" / "capes" / "teses" / f"ano={ano}").glob(
            "*.parquet"
        )
        rows[ano] = pq.read_table(parquet).to_pylist()[0]
        assert pq.read_schema(parquet).names == _nomes_do_cabecalho(
            "teses", ["AnoBase", *antigas] if ano == "2000" else ["AN_BASE", *novas]
        )
    for nome, (_, _, antigo, novo) in UNIFICADAS.items():
        esperado_a = int(antigo) if nome == "quantidade_paginas" else antigo
        esperado_b = int(novo) if nome == "quantidade_paginas" else novo
        assert rows["2000"][nome] == esperado_a, nome
        assert rows["2015"][nome] == esperado_b, nome


def test_programs_year_of_start_is_one_column_in_both_layouts(tmp_path: Path) -> None:
    case_a, case_b = CASES[1], CASES[2]
    raw = tmp_path / "raw" / "programas"
    raw.mkdir(parents=True)
    (raw / case_a.file_name).write_text(case_a.csv, "utf-8")
    (raw / case_b.file_name).write_text(case_b.csv, "utf-8")

    result = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert result.errors == []
    anos = {}
    for ano in ("2013", "2017"):
        [parquet] = (tmp_path / "lake" / "capes" / "programas" / f"ano={ano}").glob(
            "*.parquet"
        )
        anos[ano] = pq.read_table(parquet).column("ano_inicio_programa")[0].as_py()
    assert anos == {"2013": 2006, "2017": 1997}


@pytest.mark.parametrize(
    ("dataset_id", "file_name", "header", "row", "colunas"),
    [
        (
            "teses",
            "teses_2010@20261101.csv",
            "AnoBase;Regiao;NM_REGIAO",
            "2010;SUL;SUL",
            ("Regiao", "NM_REGIAO", "nome_regiao"),
        ),
        (
            "teses",
            "teses_2014@20261101.csv",
            "AN_BASE;NumeroPaginas;NR_PAGINAS",
            "2014;10;10",
            ("NumeroPaginas", "NR_PAGINAS", "quantidade_paginas"),
        ),
        (
            "programas",
            "programas_2015@20261101.csv",
            "AN_BASE;ANO_INICIO_PROGRAMA;AN_INICIO_PROGRAMA",
            "2015;2000;2000",
            ("ANO_INICIO_PROGRAMA", "AN_INICIO_PROGRAMA", "ano_inicio_programa"),
        ),
    ],
)
def test_file_with_two_headers_of_the_same_concept_fails(
    tmp_path: Path,
    dataset_id: str,
    file_name: str,
    header: str,
    row: str,
    colunas: tuple[str, str, str],
) -> None:
    """Dois cabeçalhos de eras diferentes no mesmo arquivo são um conflito: o
    arquivo falha nomeando os dois e a coluna do contrato; nada é gravado."""
    raw = tmp_path / "raw" / dataset_id
    raw.mkdir(parents=True)
    (raw / file_name).write_text(f"{header}\n{row}\n", "utf-8")

    result = converter.convert(tmp_path / "raw", tmp_path / "lake")

    assert result.converted == 0
    [erro] = result.errors
    assert all(c in erro for c in colunas)
    assert not list((tmp_path / "lake").rglob("*.parquet"))


def test_situation_date_of_courses_is_a_timestamp_with_nonzero_hour(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    csv = case.csv.replace("18SEP2012:00:00:00", "19JAN2016:11:38:47", 1)

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, "cursos")
    rows = pq.read_table(parquet).to_pylist()
    assert rows[0]["data_hora_situacao_curso"] == datetime(2016, 1, 19, 11, 38, 47)
    assert rows[1]["data_hora_situacao_curso"] == datetime(2012, 9, 18)


# --- dates: one column, one format per era -------------------------------------------


@pytest.mark.parametrize(
    ("era", "matricula", "esperado"),
    [
        ("B", "17/02/2009 00:00:00", date(2009, 2, 17)),
        ("C", "18APR2022:00:00:00", date(2022, 4, 18)),
        ("C com mês em inglês", "31MAY2022:00:00:00", date(2022, 5, 31)),
    ],
)
def test_matricula_reads_the_format_of_each_era(
    tmp_path: Path, era: str, matricula: str, esperado: date
) -> None:
    case = CASES[4]
    csv = case.csv.replace("17/02/2009 00:00:00", matricula)

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, "teses")
    assert pq.read_table(parquet).column("data_matricula")[0].as_py() == esperado, era


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("01/01/2003 00:00:00", datetime(2003, 1, 1)),  # layout B
        ("20/10/2013 01:00:00", datetime(2013, 10, 20, 1)),  # B, hora real
        ("19JAN2016:11:38:47", datetime(2016, 1, 19, 11, 38, 47)),  # layout C
        ("04NOV2018:01:00:00", datetime(2018, 11, 4, 1)),  # C, hora real
    ],
)
def test_instants_of_area_and_line_read_both_formats(
    tmp_path: Path, texto: str, esperado: datetime
) -> None:
    case = CASES[4]
    csv = case.csv.replace("01/01/2003 00:00:00", texto)

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, "teses")
    valor = pq.read_table(parquet).column("data_hora_inicio_area_concentracao")[0]
    assert valor.as_py() == esperado


def test_matricula_with_a_real_hour_is_a_failure_never_truncated(
    tmp_path: Path,
) -> None:
    case = CASES[4]
    csv = case.csv.replace("17/02/2009 00:00:00", "17/02/2009 13:45:00")

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    [erro] = result.errors
    assert "data_matricula" in erro
    assert "13:45:00" in erro
    assert not _parquets(lake, "teses")


@pytest.mark.parametrize(
    ("forma", "texto", "esperado"),
    [
        ("dd/mm/aaaa", "01/09/1986", datetime(1986, 9, 1)),
        ("dd/mm/aaaa 00:00:00", "04/06/2013 00:00:00", datetime(2013, 6, 4)),
        (
            "dd/mm/aaaa hh:mm:ss, hora real",
            "20/10/2013 01:00:00",
            datetime(2013, 10, 20, 1),
        ),
        ("DDMMMAAAA", "01FEB2012", datetime(2012, 2, 1)),
        ("dd/mmm/aa", "01/mar/12", datetime(2012, 3, 1)),
        ("DDMMMAAAA:00:00:00", "09DEC2018:00:00:00", datetime(2018, 12, 9)),
        (
            "DDMMMAAAA:hh:mm:ss, hora real",
            "04NOV2018:01:00:00",
            datetime(2018, 11, 4, 1),
        ),
    ],
)
def test_defense_date_reads_every_form_of_the_source(
    tmp_path: Path, forma: str, texto: str, esperado: datetime
) -> None:
    """A defesa mistura sete formas (inclusive ``01/mar/12`` e a hora real do horário
    de verão): todas viram o instante certo, e a hora real não é truncada."""
    case = CASES[3]

    _, lake = _convert(
        tmp_path,
        case,
        csv=";".join(case.header) + "\n" + case.row(DataDefesa=texto) + "\n",
    )

    [parquet] = _parquets(lake, "teses")
    assert pq.read_table(parquet).column("data_hora_defesa")[0].as_py() == esperado, (
        forma
    )


def test_defense_date_with_two_digit_year_uses_the_pivot(tmp_path: Path) -> None:
    case = CASES[3]
    linhas = [case.row(DataDefesa="01/mar/12"), case.row(DataDefesa="01/mar/87")]

    _, lake = _convert(
        tmp_path, case, csv=";".join(case.header) + "\n" + "\n".join(linhas) + "\n"
    )

    [parquet] = _parquets(lake, "teses")
    lidas = pq.read_table(parquet).column("data_hora_defesa").to_pylist()
    assert lidas == [datetime(2012, 3, 1), datetime(1987, 3, 1)]


# --- reconversion ------------------------------------------------------------------


def test_second_run_skips_the_typed_parquet(tmp_path: Path) -> None:
    case = CASES[0]
    _, lake = _convert(tmp_path, case)

    result = converter.convert(tmp_path / "raw", lake, datasets=["cursos"])

    assert (result.converted, result.skipped, result.errors) == (0, 1, [])


def test_parquet_written_without_contract_is_converted_again(tmp_path: Path) -> None:
    """Lake da versão anterior (texto, sem contrato): a primeira rodada o refaz."""
    case = CASES[0]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / "cursos" / case.file_name
    path.parent.mkdir(parents=True)
    path.write_text(case.csv, encoding="utf-8")
    from quantilica.analytics.lake import LakeWriter
    from quantilica.core.lake import (
        DatasetDescriptor,
        composite_file_key,
        partition_types_for,
    )

    writer = LakeWriter(
        lake / SOURCE_ID / "cursos",
        DatasetDescriptor(
            source_id=SOURCE_ID,
            dataset_id="cursos",
            alias="cursos",
            partition_keys=["ano"],
            partition_types=partition_types_for(["ano"]),
        ),
    )
    writer.write_polars(
        pl.read_csv(path, separator=";", infer_schema=False).rename(
            lambda c: c.lower()
        ),
        src=path,
        partitions={"ano": 2013},
        file_key_name=composite_file_key(path, None).lower(),
        origin_outputs=[
            output_id({"ano": 2013}, composite_file_key(path, None).lower())
        ],
    )

    result = converter.convert(raw, lake, datasets=["cursos"])

    assert result.errors == []
    assert result.converted == 1
    assert result.skipped == 0
    [parquet] = _parquets(lake, "cursos")
    assert str(pq.read_schema(parquet).field("ano_base").type) == "int32"
