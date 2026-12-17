---
dataset:
  id: teses
  fonte: capes
  titulo: Catálogo de Teses e Dissertações
  resumo: Teses, dissertações e outros trabalhos de conclusão de cursos de pós-graduação stricto sensu defendidos no Brasil, um por linha, com instituição, programa, área, autor, orientador e data de defesa.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-catalogo-de-teses-e-dissertacoes-brasil
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes do catálogo no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial
  cobertura: {inicio: "1987", fim: em-curso}
  unidade: um trabalho de conclusão (tese, dissertação ou outro) de um discente de pós-graduação stricto sensu
  granularidade: {espacial: instituição de ensino e programa (com região e UF da instituição), temporal: ano-base e data de defesa}
  formato_bruto: "CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; três layouts de colunas conforme o período"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 86}
  unidades_de_medida:
    ano_base: ano
    quantidade_paginas: páginas
    quantidade_paginas_1987_2012: páginas
    quantidade_volumes_1987_2012: volumes
  dados_pessoais:
    - {coluna: nome_discente, categoria: nome}
    - {coluna: cpf_discente, categoria: "CPF do discente, parcialmente mascarado pela fonte"}
    - {coluna: codigo_pessoa_discente, categoria: "identificador da pessoa na base da CAPES, vinculado ao CPF"}
    - {coluna: nome_orientador_1, categoria: nome}
    - {coluna: nome_orientador_2, categoria: nome}
    - {coluna: nome_orientador_3, categoria: nome}
    - {coluna: nome_orientador_4, categoria: nome}
    - {coluna: nome_coorientador_1, categoria: nome}
    - {coluna: nome_coorientador_2, categoria: nome}
    - {coluna: nome_coorientador_3, categoria: nome}
    - {coluna: nome_coorientador_4, categoria: nome}
    - {coluna: cpf_orientador_1, categoria: "CPF do orientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_orientador_2, categoria: "CPF do orientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_orientador_3, categoria: "CPF do orientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_orientador_4, categoria: "CPF do orientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_coorientador_1, categoria: "CPF do coorientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_coorientador_2, categoria: "CPF do coorientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_coorientador_3, categoria: "CPF do coorientador, parcialmente mascarado pela fonte"}
    - {coluna: cpf_coorientador_4, categoria: "CPF do coorientador, parcialmente mascarado pela fonte"}
    - {coluna: codigo_pessoa_orientador, categoria: "identificador da pessoa na base da CAPES, vinculado ao CPF"}
    - {coluna: nome_tipo_vinculo, categoria: "tipo de vínculo empregatício atual do discente"}
    - {coluna: texto_data_matricula, categoria: "data de matrícula do discente"}
  eras:
    - {desde: "1987-01", mudanca: "Layout A (41 colunas): nomes em CamelCase (AnoBase, TituloTese, Nivel), com CPF mascarado de discente e de orientadores; data no formato dd/mm/aaaa"}
    - {desde: "2013-01", mudanca: "Layout B (56 colunas lidas pelo conversor): nomes em maiúsculas com sublinhado (AN_BASE, NM_PRODUCAO), identificadores de produção, área de concentração, linha e projeto, e dados do discente e do orientador (vínculo, expectativa de atuação); datas dd/mm/aaaa hh:mm:ss"}
    - {desde: "2017-01", mudanca: "Layout C (59 colunas): acrescenta o código da instituição (CD_ENTIDADE_CAPES) e o vínculo do trabalho com produção intelectual; datas no formato ddMMMaaaa:hh:mm:ss, como 27MAR2024:00:00:00. Nos arquivos conferidos o layout C aparece de 2017 em diante"}
  revisado_em: 2026-11-09
  versao_fetcher: 0.3.0
---

# Catálogo de Teses e Dissertações

## Resumo

Registro das teses, dissertações e outros trabalhos de conclusão dos cursos de pós-graduação stricto sensu do país, com a instituição e o programa, a área de conhecimento e de avaliação, o autor, o orientador, a data de defesa, o resumo e as palavras-chave. A CAPES o alimenta a partir da coleta dos programas na Plataforma Sucupira. Serve para estudar a produção acadêmica por instituição, área, região e ano.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/teses` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2021-a-2024-catalogo-de-teses-e-dissertacoes-brasil |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes do catálogo no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial |
| Cobertura | 1987 a em-curso |
| Unidade (uma linha) | um trabalho de conclusão (tese, dissertação ou outro) de um discente de pós-graduação stricto sensu |
| Granularidade | espacial: instituição de ensino e programa (com região e UF da instituição); temporal: ano-base e data de defesa |
| Formato bruto | CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; três layouts de colunas conforme o período |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 86 |
| Unidades de medida | `ano_base`: ano; `quantidade_paginas`: páginas; `quantidade_paginas_1987_2012`: páginas; `quantidade_volumes_1987_2012`: volumes |
| Dados pessoais | `nome_discente` (nome); `cpf_discente` (CPF do discente, parcialmente mascarado pela fonte); `codigo_pessoa_discente` (identificador da pessoa na base da CAPES, vinculado ao CPF); `nome_orientador_1` (nome); `nome_orientador_2` (nome); `nome_orientador_3` (nome); `nome_orientador_4` (nome); `nome_coorientador_1` (nome); `nome_coorientador_2` (nome); `nome_coorientador_3` (nome); `nome_coorientador_4` (nome); `cpf_orientador_1` (CPF do orientador, parcialmente mascarado pela fonte); `cpf_orientador_2` (CPF do orientador, parcialmente mascarado pela fonte); `cpf_orientador_3` (CPF do orientador, parcialmente mascarado pela fonte); `cpf_orientador_4` (CPF do orientador, parcialmente mascarado pela fonte); `cpf_coorientador_1` (CPF do coorientador, parcialmente mascarado pela fonte); `cpf_coorientador_2` (CPF do coorientador, parcialmente mascarado pela fonte); `cpf_coorientador_3` (CPF do coorientador, parcialmente mascarado pela fonte); `cpf_coorientador_4` (CPF do coorientador, parcialmente mascarado pela fonte); `codigo_pessoa_orientador` (identificador da pessoa na base da CAPES, vinculado ao CPF); `nome_tipo_vinculo` (tipo de vínculo empregatício atual do discente); `texto_data_matricula` (data de matrícula do discente) |
| Eras | 1987-01: Layout A (41 colunas): nomes em CamelCase (AnoBase, TituloTese, Nivel), com CPF mascarado de discente e de orientadores; data no formato dd/mm/aaaa; 2013-01: Layout B (56 colunas lidas pelo conversor): nomes em maiúsculas com sublinhado (AN_BASE, NM_PRODUCAO), identificadores de produção, área de concentração, linha e projeto, e dados do discente e do orientador (vínculo, expectativa de atuação); datas dd/mm/aaaa hh:mm:ss; 2017-01: Layout C (59 colunas): acrescenta o código da instituição (CD_ENTIDADE_CAPES) e o vínculo do trabalho com produção intelectual; datas no formato ddMMMaaaa:hh:mm:ss, como 27MAR2024:00:00:00. Nos arquivos conferidos o layout C aparece de 2017 em diante |
| Revisado em | 2026-11-09 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- O fetcher baixa os arquivos CSV dos pacotes "Catálogo de Teses e Dissertações - Brasil" do portal de dados abertos da CAPES: 1987 a 2012, 2013 a 2016, 2017 a 2020 e 2021 a 2024. Cada pacote traz um CSV e um XLSX por ano-base; o fetcher usa o CSV.
- No bruto, cada ano é `teses_<AAAA>@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`), ou, sem ela, a data do CKAN.
- Conferido em 2026-12-17 pela listagem do bruto: 38 arquivos, de 1987 a 2024, um por ano, sem lacunas.
- A conversão também aceita CSVs dentro de um ZIP. Documentação, provas e arquivos temporários não são convertidos: só entram arquivos CSV cujo nome contenha `tese`, `dissertacao`, `btd` ou `dados_` (e não `programa` nem `curso`).

## Conteúdo

- Unidade de análise: um trabalho de conclusão. Os metadados oficiais descrevem o universo como "discentes de pós-graduação no Brasil" e a unidade como "produto".
- Cobertura anunciada pela fonte: 1987 a 2024, em quatro pacotes (1987 a 2012, 2013 a 2016, 2017 a 2020, 2021 a 2024). O pacote mais recente tem metadado de 2025-12-01.
- Volume anunciado pelo metadado oficial: 82.690 trabalhos em 2021, 84.085 em 2022, 91.463 em 2023 e 91.833 em 2024; 67.534 em 2013. Não foi feita contagem integral dos arquivos (amostra de 2026-11-09).
- Eras (três layouts de colunas):
    - **Layout A, 1987 a 2012:** 41 colunas em CamelCase. Os campos de pessoa vêm com o CPF mascarado.
    - **Layout B, 2013 a 2016:** 56 colunas lidas, a partir da Plataforma Sucupira, com identificadores de produção, de área de concentração, linha de pesquisa e projeto.
    - **Layout C, 2017 em diante:** 59 colunas; inclui `codigo_ies`, `possui_vinculo_producao` e `codigos_add_producao_vinculo`.
- Os tipos de trabalho mudam: no layout A só há mestrado, doutorado e profissionalizante; a partir de 2013 existe o subtipo da produção (`nome_subtipo_producao`) e, em 2024, também aparecem formatos como material didático, produto ou processo, projeto técnico e artigo (amostra de 2024).

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/teses.columns.toml`): nome no lake, nome na fonte (os de todas as eras, quando mudam), tipo, descrição e unidade. As descrições seguem os metadados oficiais da CAPES; onde a fonte não define a variável, a célula diz "não informado pela fonte". Colunas de data e hora ficam como texto (prefixo `texto_`), porque os formatos da fonte (`DDMMMAAAA:HH:MM:SS` e `DD/MM/AAAA HH:MM:SS`) ainda não têm leitor no motor de conversão. A coluna "Período" fica vazia: o esquema de referência vem de um lake de ensaio, que não representa os anos de cada layout; os anos em que cada coluna existe estão na descrição. Os layouts são A (1987 a 2012), B (2013 a 2016) e C (2017 em diante); a coluna que só existe em alguns deles fica nula nos demais.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano_base` | `AnoBase` / `AN_BASE` | inteiro | Ano-base das atividades declaradas pelo programa à CAPES, com quatro dígitos. É também a origem da partição `ano` do lake. | ano | — |
| `codigo_programa` | `CodigoPrograma` / `CD_PROGRAMA` | texto | Código do programa de pós-graduação na CAPES, com 13 caracteres (os 8 primeiros são o código da instituição), como 33005010005P4. | — | — |
| `codigo_ies` | `CD_ENTIDADE_CAPES` / `CD_ENTIDADE_ENSINO` / `CodigoIes` | texto | Código da instituição de ensino superior (IES) na CAPES, com 8 dígitos. Só existe nos arquivos de 2017 em diante; antes fica nulo. | — | — |
| `sigla_ies` | `SiglaIes` / `SG_ENTIDADE_ENSINO` | texto | Sigla da instituição de ensino superior do programa, como a fonte publica (pode trazer o campus, como UNESP/ARAR). | — | — |
| `nome_ies` | `NomeIes` / `NM_ENTIDADE_ENSINO` | texto | Nome da instituição de ensino superior do programa. | — | — |
| `nome_programa` | `NomePrograma` / `NM_PROGRAMA` | texto | Nome do programa de pós-graduação, informado pela instituição e aprovado pelo Ministério da Educação. | — | — |
| `nome_regiao` | `NM_REGIAO` | texto | Nome da região do país onde fica a instituição ou o programa: NORTE, NORDESTE, SUDESTE, SUL ou CENTRO-OESTE. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_regiao_1987_2012` | `Regiao` | texto | Nome da região do país onde fica a instituição ou o programa: NORTE, NORDESTE, SUDESTE, SUL ou CENTRO-OESTE. Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `nome_regiao`. | — | — |
| `sigla_uf` | `SG_UF_IES` | texto | Sigla da unidade da federação da instituição, com 2 letras. Só existe nos arquivos de 2013 em diante. | — | — |
| `sigla_uf_1987_2012` | `Uf` | texto | Sigla da unidade da federação da instituição, com 2 letras. Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `sigla_uf`. | — | — |
| `nome_uf` | `NM_UF_IES` | texto | Nome da unidade da federação da instituição. Só existe nos arquivos de 2013 em diante; antes fica nulo. | — | — |
| `codigo_grande_area` | `CD_GRANDE_AREA_CONHECIMENTO` | texto | Código da grande área de conhecimento do programa, com 8 dígitos. Só existe nos arquivos de 2013 em diante. | — | — |
| `codigo_grande_area_1987_2012` | `GrandeAreaCodigo` | texto | Código da grande área de conhecimento do programa, com 8 dígitos. Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `codigo_grande_area`. | — | — |
| `nome_grande_area` | `GrandeArea` / `NM_GRANDE_AREA_CONHECIMENTO` | texto | Nome da grande área de conhecimento do programa (por exemplo, Ciências da Saúde, Engenharias, Multidisciplinar). Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_grande_area_1987_2012` | `GrandeAreaDescricao` | texto | Nome da grande área de conhecimento do programa (por exemplo, Ciências da Saúde, Engenharias, Multidisciplinar). Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `nome_grande_area`. | — | — |
| `codigo_area_conhecimento` | `CD_AREA_CONHECIMENTO` | texto | Código da área de conhecimento do programa, com 8 dígitos. Só existe nos arquivos de 2013 em diante. | — | — |
| `codigo_area_conhecimento_1987_2012` | `AreaConhecimentoCodigo` | texto | Código da área de conhecimento do programa, com 8 dígitos. Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `codigo_area_conhecimento`. | — | — |
| `nome_area_conhecimento` | `AreaConhecimento` / `NM_AREA_CONHECIMENTO` | texto | Nome da área de conhecimento do programa, na tabela de áreas do conhecimento da CAPES. | — | — |
| `codigo_subarea_conhecimento` | `CD_SUBAREA_CONHECIMENTO` | texto | Código da subárea de conhecimento do programa, com 8 dígitos; a fonte usa NA quando não se aplica. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_subarea_conhecimento` | `NM_SUBAREA_CONHECIMENTO` | texto | Nome da subárea de conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. Só existe nos arquivos de 2013 em diante. | — | — |
| `codigo_especialidade` | `CD_ESPECIALIDADE` | texto | Código da especialidade do conhecimento do programa, com 8 dígitos; a fonte usa NA quando não se aplica. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_especialidade` | `NM_ESPECIALIDADE` | texto | Nome da especialidade do conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_area_avaliacao` | `AreaAvaliacao` / `NM_AREA_AVALIACAO` | texto | Nome da área de avaliação do programa, a que a CAPES o vincula para fins de avaliação. | — | — |
| `codigo_producao_intelectual` | `ID_PRODUCAO_INTELECTUAL` | texto | Identificador da tese, dissertação ou outro trabalho na base da CAPES. Só existe nos arquivos de 2013 em diante; pode se repetir entre linhas do mesmo trabalho. | — | — |
| `codigo_add_producao_intelectual` | `ID_ADD_PRODUCAO_INTELECTUAL` | texto | Identificação do trabalho no ano-base e no programa na base da CAPES; é único por linha nos arquivos de 2013 em diante, que são os únicos que a trazem. | — | — |
| `codigo_subtipo_producao` | `ID_SUBTIPO_PRODUCAO` | texto | Identificador do subtipo do trabalho. Segundo a fonte, segue o grau: tese para doutorado; dissertação para mestrado; no mestrado profissional há outras modalidades de trabalho de conclusão. | — | — |
| `nome_subtipo_producao` | `NM_SUBTIPO_PRODUCAO` | texto | Nome do subtipo do trabalho (por exemplo, DISSERTAÇÃO, TESE, ARTIGO, PROJETO TÉCNICO, MATERIAL DIDÁTICO E INSTRUCIONAL). | — | — |
| `codigo_area_concentracao` | `ID_AREA_CONCENTRACAO` | texto | Identificador da área de concentração do programa a que o trabalho está vinculado. | — | — |
| `nome_area_concentracao` | `NM_AREA_CONCENTRACAO` | texto | Nome da área de concentração do programa a que o trabalho está vinculado; pode vir NÃO INFORMADO. | — | — |
| `codigo_linha_pesquisa` | `ID_LINHA_PESQUISA` | texto | Identificador da linha de pesquisa do programa a que o trabalho está vinculado. | — | — |
| `nome_linha_pesquisa` | `NM_LINHA_PESQUISA` | texto | Nome da linha de pesquisa do programa a que o trabalho está vinculado. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_linha_pesquisa_1987_2012` | `LinhaPesquisa` | texto | Descrição da linha de pesquisa do programa a que o trabalho está vinculado. Coluna dos arquivos de 1987 a 2012; de 2013 em diante o dado está em `nome_linha_pesquisa`. | — | — |
| `codigo_projeto` | `ID_PROJETO` | texto | Identificador do projeto de pesquisa do programa a que o trabalho está vinculado. | — | — |
| `nome_projeto` | `NM_PROJETO` | texto | Nome do projeto de pesquisa do programa a que o trabalho está vinculado. | — | — |
| `texto_data_hora_inicio_area_concentracao` | `DH_INICIO_AREA_CONC` | texto | Data e hora de início da área de concentração, como texto no formato da fonte: DD/MM/AAAA HH:MM:SS nos arquivos de 2013 a 2016 e DDMMMAAAA:HH:MM:SS (como 09JUN2014:00:00:00) de 2017 em diante, ou seja, dois formatos na mesma coluna. Fica como texto porque o motor de conversão ainda não lê esses formatos. | — | — |
| `texto_data_hora_fim_area_concentracao` | `DH_FIM_AREA_CONC` | texto | Data e hora de fim da área de concentração, como texto no formato da fonte (dois formatos, como em `texto_data_hora_inicio_area_concentracao`); nulo quando a área continua ativa. | — | — |
| `texto_data_hora_inicio_linha_pesquisa` | `DH_INICIO_LINHA` | texto | Data e hora de início da linha de pesquisa, como texto no formato da fonte (dois formatos, como em `texto_data_hora_inicio_area_concentracao`). | — | — |
| `texto_data_hora_fim_linha_pesquisa` | `DH_FIM_LINHA` | texto | Data e hora de fim da linha de pesquisa, como texto no formato da fonte (dois formatos, como em `texto_data_hora_inicio_area_concentracao`); nulo quando a linha continua ativa. | — | — |
| `cpf_discente` | `DocumentoDiscente` / `NR_DOCUMENTO_DISCENTE` | texto | CPF do discente, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `codigo_pessoa_discente` | `ID_PESSOA_DISCENTE` | texto | Identifica o discente como pessoa na base da CAPES, vinculado ao CPF; é o mesmo em qualquer vínculo, grau e programa. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_discente` | `Autor` / `NM_AUTOR` / `NM_DISCENTE` | texto | Nome do autor do trabalho, o discente. | — | — |
| `titulo` | `TituloTese` / `Titulo_Tese` / `NM_PRODUCAO` / `DS_TITULO` | texto | Título da tese, dissertação ou outro trabalho de conclusão. | — | — |
| `nome_grau_academico` | `Nivel` / `GrauAcademico` / `NM_GRAU_ACADEMICO` | texto | Grau acadêmico do trabalho. Nos arquivos de 1987 a 2012 vem como Mestrado, Doutorado ou Profissionalizante (a coluna da fonte é o nível do programa); de 2013 em diante, como MESTRADO, DOUTORADO, MESTRADO PROFISSIONAL ou DOUTORADO PROFISSIONAL, em maiúsculas. A grafia não é unificada. | — | — |
| `codigo_grau_academico` | `ID_GRAU_ACADEMICO` | texto | Identificador do grau acadêmico do discente em 31 de dezembro do ano-base (27 mestrado, 28 doutorado, 30 mestrado profissional, 31 doutorado profissional). Só existe nos arquivos de 2013 em diante. | — | — |
| `texto_data_defesa` | `DataDefesa` / `DT_DEFESA` / `DT_TITULACAO` | texto | Data de defesa, que a fonte define como a data da titulação do autor, como texto no formato da fonte: DD/MM/AAAA (1987 a 2012), DD/MM/AAAA HH:MM:SS (2013 a 2016) e DDMMMAAAA:HH:MM:SS (2017 em diante), três formatos na mesma coluna. Fica como texto porque o motor de conversão ainda não lê esses formatos; quando ler, a coluna vira `data_defesa` (date). | — | — |
| `palavras_chave` | `PalavrasChave` / `DS_PALAVRA_CHAVE` | texto | Palavras-chave do trabalho, em português; o separador varia (espaços repetidos, vírgula ou ponto e vírgula). | — | — |
| `palavras_chave_ingles` | `DS_KEYWORD` | texto | Palavras-chave (keywords) do trabalho, em geral em inglês. Só existe nos arquivos de 2013 em diante. | — | — |
| `numero_volume` | `NR_VOLUME` | texto | Volume do trabalho depositado na biblioteca. Fica como texto porque a fonte traz algarismos romanos e códigos além de números. Só existe nos arquivos de 2013 em diante. | — | — |
| `quantidade_volumes_1987_2012` | `Volume` | inteiro | Número de volumes impressos, encadernados e depositados na biblioteca depositária. Coluna dos arquivos de 1987 a 2012; -1 (desconhecido) vira nulo. De 2013 em diante o dado está em `numero_volume`. | volumes | — |
| `quantidade_paginas` | `NR_PAGINAS` | inteiro | Número de páginas do trabalho. A fonte traz valores absurdos que são mantidos como vieram (como 9999999999 ou datas digitadas no lugar das páginas); por causa deles o tipo é de 64 bits. Só existe nos arquivos de 2013 em diante. | páginas | — |
| `quantidade_paginas_1987_2012` | `NumeroPaginas` | inteiro | Número de páginas do trabalho. Coluna dos arquivos de 1987 a 2012; -1 (desconhecido) vira nulo. De 2013 em diante o dado está em `quantidade_paginas`. | páginas | — |
| `descricao_biblioteca_depositaria` | `DS_BIBLIOTECA_DEPOSITARIA` | texto | Descrição da biblioteca depositária do trabalho; texto livre, às vezes um endereço da internet, ou NÃO INFORMADO. Só existe nos arquivos de 2013 em diante. | — | — |
| `descricao_biblioteca_depositaria_1987_2012` | `BibliotecaDepositaria` | texto | Descrição da biblioteca depositária do trabalho, em texto livre. Coluna dos arquivos de 1987 a 2012, quase sempre vazia; de 2013 em diante o dado está em `descricao_biblioteca_depositaria`. | — | — |
| `nome_idioma` | `NM_IDIOMA` | texto | Idioma do trabalho, em maiúsculas e sem acento (PORTUGUES, INGLES, ESPANHOL e outros). Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_idioma_1987_2012` | `Idioma` | texto | Idioma do trabalho, com a grafia dos arquivos de 1987 a 2012 (Português, Inglês, Outro); quase sempre vazio. De 2013 em diante o dado está em `nome_idioma`. | — | — |
| `resumo` | `ResumoTese` / `DS_RESUMO` | texto | Resumo do trabalho, em português. | — | — |
| `resumo_ingles` | `DS_ABSTRACT` | texto | Resumo do trabalho em inglês (abstract). Só existe nos arquivos de 2013 em diante. | — | — |
| `url_do_texto_completo` | `LinkTese` / `DS_URL_TEXTO_COMPLETO` | texto | Endereço do texto completo do trabalho. Nos arquivos de 2013 em diante todas as linhas trazem um endereço de consulta na Plataforma Sucupira. | — | — |
| `url_do_texto_completo_1987_2012` | `URLTextoCompleto` | texto | Endereço do texto completo do trabalho. Coluna dos arquivos de 1987 a 2012, quase sempre vazia; de 2013 em diante o dado está em `url_do_texto_completo`. | — | — |
| `cpf_orientador_1` | `DocumentoOrientador_1` | texto | CPF do orientador 1 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_orientador_1` | `Orientador_1` / `Orientador` / `NM_ORIENTADOR` | texto | Nome do orientador do trabalho (o primeiro, nos arquivos de 1987 a 2012, que trazem até 4). Nos arquivos de 2013 em diante cada linha tem um orientador. | — | — |
| `cpf_orientador_2` | `DocumentoOrientador_2` | texto | CPF do orientador 2 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_orientador_2` | `Orientador_2` | texto | Nome do orientador 2 do trabalho. | — | — |
| `cpf_orientador_3` | `DocumentoOrientador_3` | texto | CPF do orientador 3 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_orientador_3` | `Orientador_3` | texto | Nome do orientador 3 do trabalho. | — | — |
| `cpf_orientador_4` | `DocumentoOrientador_4` | texto | CPF do orientador 4 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_orientador_4` | `Orientador_4` | texto | Nome do orientador 4 do trabalho. | — | — |
| `cpf_coorientador_1` | `DocumentoCoOrientador_1` | texto | CPF do coorientador 1 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_coorientador_1` | `CoOrientador_1` / `CoOrientador` / `NM_COORIENTADOR` | texto | Nome do coorientador do trabalho (o primeiro, nos arquivos de 1987 a 2012, que trazem até 4). | — | — |
| `cpf_coorientador_2` | `DocumentoCoOrientador_2` | texto | CPF do coorientador 2 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_coorientador_2` | `CoOrientador_2` | texto | Nome do coorientador 2 do trabalho. | — | — |
| `cpf_coorientador_3` | `DocumentoCoOrientador_3` | texto | CPF do coorientador 3 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_coorientador_3` | `CoOrientador_3` | texto | Nome do coorientador 3 do trabalho. | — | — |
| `cpf_coorientador_4` | `DocumentoCoOrientador_4` | texto | CPF do coorientador 4 do trabalho, nos arquivos de 1987 a 2012. A fonte publica o CPF parcialmente mascarado (formato 999*****999, às vezes entre parênteses) e o valor é mantido como veio; há registros com texto livre ou xxx no lugar do número. | — | — |
| `nome_coorientador_4` | `CoOrientador_4` | texto | Nome do coorientador 4 do trabalho. | — | — |
| `codigo_pessoa_orientador` | `ID_PESSOA_ORIENTADOR` | texto | Identifica o orientador do trabalho como pessoa na base da CAPES, vinculado ao CPF. Só existe nos arquivos de 2013 em diante. | — | — |
| `categoria_orientador` | `DS_CATEGORIA_ORIENTADOR` | texto | Categoria do orientador no programa (DOCENTE, PARTICIPANTE EXTERNO, PÓS-DOC ou NÃO INFORMADO). Só existe nos arquivos de 2013 em diante. | — | — |
| `categoria_docente` | `NM_CATEGORIA_DOCENTE` | texto | Categoria do docente, quando o orientador é docente do programa (PERMANENTE, COLABORADOR, VISITANTE); do contrário, NÃO INFORMADO ou NÃO SE APLICA. Só existe nos arquivos de 2013 em diante. | — | — |
| `orientador_participou_banca` | `IN_ORIENT_PARTICIPOU_BANCA` | lógico | Verdadeiro quando o orientador participou da banca (1 na fonte); falso quando não (0). Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_tipo_vinculo` | `NM_TP_VINCULO` | texto | Tipo de vínculo empregatício atual do discente (CLT, SERVIDOR PÚBLICO, COLABORADOR, BOLSA DE FIXAÇÃO, APOSENTADO ou NÃO INFORMADO). Só existe nos arquivos de 2013 em diante. | — | — |
| `codigo_expectativa_atuacao` | `ID_TP_EXPECTATIVA_ATUACAO` | texto | Identificador do tipo de expectativa de atuação profissional do discente. Só existe nos arquivos de 2013 em diante. | — | — |
| `nome_expectativa_atuacao` | `NM_EXPECTATIVA_ATUACAO` | texto | Expectativa de atuação profissional do discente (por exemplo, ENSINO E PESQUISA, EMPRESAS, PROFISSIONAL AUTÔNOMO, OUTROS, NÃO INFORMADO). Só existe nos arquivos de 2013 em diante. | — | — |
| `atua_na_mesma_area` | `IN_TRABALHO_MESMA_AREA` | lógico | Segundo a fonte, indica se a atuação profissional esperada do concluinte é na mesma área da formação: verdadeiro (1) ou falso (0). Só existe nos arquivos de 2013 em diante. | — | — |
| `texto_data_matricula` | `DT_MATRICULA` | texto | Data de matrícula do discente no programa, como texto no formato da fonte: DD/MM/AAAA HH:MM:SS (2013 a 2016) e DDMMMAAAA:HH:MM:SS (2017 em diante), dois formatos na mesma coluna. Fica como texto porque o motor de conversão ainda não lê esses formatos. | — | — |
| `possui_vinculo_producao` | `IN_TCC_COM_VINCULO_PRODUCAO` | lógico | Verdadeiro quando o trabalho de conclusão tem vínculo com alguma produção intelectual (SIM na fonte). A fonte só preenche o SIM; sem vínculo a célula vem vazia e o valor é nulo, não falso. Só existe nos arquivos de 2017 em diante. | — | — |
| `codigos_add_producao_vinculo` | `ID_ADD_PRODUCAO_VINCULO_CT` | texto | Identificadores das produções intelectuais vinculadas ao trabalho, separados por barra vertical quando são várias (por exemplo, 27406169 \| 27406170). Só existe nos arquivos de 2017 em diante. | — | — |

## No lake

- Dataset `capes/teses`, particionado por `ano`, um conjunto de Parquet por arquivo de origem.
- O Parquet é tipado (veja a tabela Variáveis): `ano_base` é inteiro (`int32`), `quantidade_paginas` e `quantidade_paginas_1987_2012` e `quantidade_volumes_1987_2012` são inteiros, os indicadores `0`/`1` e `SIM` são lógicos (`atua_na_mesma_area`, `orientador_participou_banca`, `possui_vinculo_producao`) e o resto é texto, inclusive códigos (sem perda de zeros à esquerda) e datas (`texto_data_*`, em três formatos). Todas as colunas do contrato estão em todos os Parquets: a que o layout não tem vem nula.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252; bytes indefinidos viram o caractere de controle de mesmo código, sem perda.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/teses.columns.toml`), que também guarda o nome de cada coluna na fonte, nos três layouts. Os sinônimos de cabeçalho que o conversor antigo reconhecia seguem valendo: `TituloTese`, `NM_PRODUCAO` e `DS_TITULO` viram `titulo`; `Autor`, `NM_AUTOR` e `NM_DISCENTE`, `nome_discente`; `Nivel` e `NM_GRAU_ACADEMICO`, `nome_grau_academico`; `Orientador_1` e `NM_ORIENTADOR`, `nome_orientador_1`; `CD_ENTIDADE_CAPES` e `CD_ENTIDADE_ENSINO`, `codigo_ies`; `DataDefesa` e `DT_TITULACAO`, `texto_data_defesa`. Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome da coluna na mensagem, até o contrato declará-la; um arquivo que traga duas colunas sinônimas ao mesmo tempo (por exemplo `CD_ENTIDADE_ENSINO` e `CD_ENTIDADE_CAPES`) também falha, nomeando as duas.
- Onde o conversor antigo mantinha duas colunas para o mesmo conceito (uma por layout), o lake as mantém separadas, e a do layout A leva o sufixo `_1987_2012`: `nome_regiao_1987_2012` e `nome_regiao`, `sigla_uf_1987_2012` e `sigla_uf`, `nome_grande_area_1987_2012` e `nome_grande_area`, `quantidade_paginas_1987_2012` e `quantidade_paginas`, entre outras. Dois nomes fogem do sufixo: `url_do_texto_completo` e `numero_volume` (layouts B e C). O casamento de cabeçalho ignora caixa e pontuação, e o nome de uma coluna também casa com o cabeçalho que ele iguala; `url_texto_completo` e `volume` igualariam os cabeçalhos `URLTextoCompleto` e `Volume` do layout A, que pertencem às colunas `url_do_texto_completo_1987_2012` e `quantidade_volumes_1987_2012`.
- Nulos: `-1` em `quantidade_paginas_1987_2012` (297 linhas) e em `quantidade_volumes_1987_2012` (298 linhas) vira nulo, por sentinela declarada no contrato. Os 1.671.169 registros do lake anterior passam pelo contrato sem nenhuma falha de conversão (varredura integral, conferida em 2026-12-17).
- A partição `ano` vem da coluna do ano-base de cada linha (primeiro número de 4 dígitos entre 1900 e 2100); linha sem ano válido vai para a partição de quarentena, sem ano inventado. Um ano-base que não é número derruba a conversão do arquivo.
- O esquema de referência (`teses.schema.json`) reúne as 86 colunas, gerado de uma conversão de ensaio de um arquivo de cada layout (1987, 2013 e 2017); a chave não é declarada: ver cuidados de uso.

## Cuidados de uso

- **Três layouts com nomes diferentes para o mesmo conceito.** Região é `nome_regiao_1987_2012` (1987 a 2012) e `nome_regiao` (2013 em diante); UF é `sigla_uf_1987_2012` e `sigla_uf`; grande área é `nome_grande_area_1987_2012` e `nome_grande_area`; páginas são `quantidade_paginas_1987_2012` e `quantidade_paginas`. Para uma série longa, una as colunas com `pl.coalesce` (os tipos são os mesmos, exceto as páginas: `int32` e `int64`). Evidência: esquemas das amostras de 1987, 2013 e 2024 (conferido em 2026-11-09, versão 0.3.0).
- **`resumo` e `resumo_ingles`.** Nos layouts B e C (2013 em diante), `resumo` é o resumo em português (`DS_RESUMO`) e `resumo_ingles` o abstract em inglês (`DS_ABSTRACT`). No layout A (1987 a 2012) só existe `resumo` (de `ResumoTese`), e `resumo_ingles` fica nulo. A coluna `abstract` do lake anterior passa a se chamar `resumo_ingles`.
- **Datas em três formatos de texto.** `texto_data_defesa`, `texto_data_matricula` e as quatro `texto_data_hora_*` ficam como texto, em `dd/mm/aaaa` (1987 a 2012), `dd/mm/aaaa hh:mm:ss` (2013 a 2016) e `27MAR2024:00:00:00` (2017 em diante; mês abreviado em inglês). Converta por layout antes de comparar. O motor de conversão ainda não lê esses formatos; quando ler, `texto_data_defesa` vira `data_defesa` (date).
- **Valores ausentes aparecem de formas diferentes.** Vazio (nulo no lake), `NÃO INFORMADO`, `NA` e `NÃO SE APLICA` convivem; `quantidade_paginas` e `quantidade_paginas_1987_2012` valem `0` em 534 de 2.162 linhas na amostra de 2024 e em 285 de 4.496 na de 1987, o que provavelmente significa páginas não informadas (hipótese, a fonte não define). `quantidade_paginas` traz valores absurdos que o lake mantém (`9999999999`, ou datas digitadas no lugar das páginas, como `28082014`); por isso é `int64`.
- **CPF e nomes.** `cpf_discente`, `cpf_orientador_*` e `cpf_coorientador_*` são o CPF mascarado pela fonte (texto, como vem), mas ainda são dados pessoais; em 1987, quase todas as linhas da amostra trazem o mesmo valor `999*****999`, e há registros com texto livre no lugar do número. `nome_discente`, `nome_orientador_*` e `nome_coorientador_*` são nomes de pessoas; trate o dado conforme a legislação de proteção de dados.
- **Sem chave única entre eras.** O layout A não tem identificador de trabalho. Nos layouts B e C, `codigo_add_producao_intelectual` é único por linha nas amostras de 2013, 2020 e 2024, e o metadado oficial a lista como chave junto com o ano-base e o programa.
- **Reenvios.** Segundo a fonte, os programas podem retificar dados depois do envio, e o metadado de 2021 a 2024 afirma que os anos de 2021 e 2022 foram atualizados com a reabertura do calendário; a versão coletada de cada ano pode mudar.

## Exemplos

Como cada layout tem colunas que os outros não têm, leia cada ano separadamente e una com `how="diagonal"`. Trabalhos por ano, grande área e grau acadêmico em 2018 a 2024 (layout C, que traz `nome_grande_area`):

```python
from pathlib import Path

import polars as pl

raiz = Path("lake/capes/teses")
teses = pl.concat(
    [
        pl.scan_parquet(d / "*.parquet").with_columns(ano=pl.lit(int(d.name[4:])))
        for d in sorted(raiz.glob("ano=[0-9]*"))
    ],
    how="diagonal",
)
resumo = (
    teses.filter(pl.col("ano").is_between(2018, 2024))
    .group_by("ano", "nome_grande_area", "nome_grau_academico")
    .agg(pl.len().alias("trabalhos"))
    .sort("ano", "nome_grande_area", "nome_grau_academico")
    .collect()
)
```

Trabalhos por ano e região da instituição, unindo as duas colunas da região (`nome_regiao_1987_2012` no layout A, `nome_regiao` nos layouts B e C):

```python
por_regiao = (
    teses.with_columns(
        pl.coalesce("nome_regiao_1987_2012", "nome_regiao").alias("regiao_ies")
    )
    .group_by("ano", "regiao_ies")
    .agg(pl.len().alias("trabalhos"))
    .sort("ano", "regiao_ies")
    .collect()
)
```

## Referências

- Pacote 2021 a 2024: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-catalogo-de-teses-e-dissertacoes-brasil
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-2020-catalogo-de-teses-e-dissertacoes-da-capes
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/catalogo-de-teses-e-dissertacoes-de-2013-a-2016
- Pacote 1987 a 2012: https://dadosabertos.capes.gov.br/dataset/1987-a-2012-catalogo-de-teses-e-dissertacoes-brasil
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/336 (2021 a 2024), https://metadados.capes.gov.br/index.php/catalog/288 (2017 a 2020), https://metadados.capes.gov.br/index.php/catalog/115 (2013 a 2016) e https://metadados.capes.gov.br/index.php/catalog/181 (1987 a 2012)
- Catálogo de Teses e Dissertações da CAPES: https://catalogodeteses.capes.gov.br
