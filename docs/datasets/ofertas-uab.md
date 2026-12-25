---
dataset:
  id: ofertas-uab
  fonte: capes
  titulo: Ofertas de cursos do Programa Universidade Aberta do Brasil (UAB)
  resumo: Ofertas de cursos de educação a distância do programa Universidade Aberta do Brasil, por instituição, curso e polo de apoio presencial, com a contagem de alunos por situação (cadastrados, em curso, formados, desistentes e outras), de 2013 a 2025, por ano de início da oferta.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Educação a Distância (DED)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-programa-universidade-aberta-do-brasil-uab
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes do Programa UAB no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: por ano de início da oferta, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência
  cobertura: {inicio: "2013", fim: em-curso}
  unidade: a oferta de um curso por uma instituição em um polo de apoio presencial, entre as que começaram em um ano, com a contagem de alunos por situação
  granularidade: {espacial: "polo de apoio presencial (município)", temporal: ano de início da oferta}
  formato_bruto: "CSV por ano de início da oferta, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; separador vírgula de 2013 a 2020 e ponto e vírgula de 2021 em diante; quatro layouts de colunas conforme o período"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 35}
  unidades_de_medida:
    ano_inicio_oferta: ano
    quantidade_cadastrados: alunos
    quantidade_ingressantes: alunos
    quantidade_cursando: alunos
    quantidade_matriculados: alunos
    quantidade_desvinculados: alunos
    quantidade_desistentes: alunos
    quantidade_falecidos: alunos
    quantidade_formados: alunos
    quantidade_trancados: alunos
    quantidade_retidos_tcc: alunos
    quantidade_transferidos: alunos
    quantidade_nao_concluintes: alunos
    quantidade_matriculas_canceladas: alunos
    quantidade_nao_matriculados_semestre: alunos
  dados_pessoais:
    - {coluna: email_polo, categoria: "e-mail de contato do polo (parte dos endereços é de provedores gratuitos e pode ser de uma pessoa)"}
    - {coluna: telefone_polo, categoria: "telefone de contato do polo (pode ser de uma pessoa)"}
  eras:
    - {desde: "2013-01", mudanca: "Layout A (23 colunas, separador vírgula): só o nome da instituição, sem a sigla; sem a marca de formação de professores e sem as matrículas canceladas; contagens de cadastrados, em curso, desvinculados, falecidos, formados, trancados, desistentes, retidos no TCC, transferidos e não concluintes"}
    - {desde: "2017-01", mudanca: "Layout B (26 colunas, vírgula): acrescenta SG_INSTITUICAO_ENSINO, ST_FORMACAO_PROFESSORES (SIM e NÃO) e QT_MATRICULA_CANCELADA"}
    - {desde: "2021-01", mudanca: "Layout C (26 colunas): as mesmas colunas do layout B, com o separador ponto e vírgula"}
    - {desde: "2024-01", mudanca: "Layout D (33 colunas): acrescenta endereço, bairro, telefone e e-mail do polo; QT_CADASTRADOS e QT_CURSANDO deixam de existir e entram QT_INGRESSANTES, QT_MATRICULADOS e QT_NAO_MATRICULADO_SEMESTRE; as contagens de formados, trancados e retidos no TCC passam ao plural nos cabeçalhos; a marca de formação de professores passa a S e N"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.6.4
---

# Ofertas de cursos do Programa Universidade Aberta do Brasil (UAB)

## Resumo

Cada linha é a oferta de um curso de educação a distância do programa Universidade Aberta do Brasil (UAB) por uma instituição pública de ensino superior (IES) em um polo de apoio presencial, entre as ofertas que começaram em um ano, com a contagem dos alunos por situação (cadastrados, em curso, formados, desvinculados, desistentes, trancados e outras). A CAPES extrai os dados do Sistema de Gestão do Programa UAB (SisUAB) e os publica por ano de início da oferta. Serve para ver onde e por quem os cursos são ofertados e quantos alunos chegam à formatura; **não traz bolsistas nem pagamentos**, que estão em [`bolsistas-uab`](bolsistas-uab.md).

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/ofertas-uab` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Educação a Distância (DED) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2023-a-2025-programa-universidade-aberta-do-brasil-uab |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes do Programa UAB no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | por ano de início da oferta, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência |
| Cobertura | 2013 a em-curso |
| Unidade (uma linha) | a oferta de um curso por uma instituição em um polo de apoio presencial, entre as que começaram em um ano, com a contagem de alunos por situação |
| Granularidade | espacial: polo de apoio presencial (município); temporal: ano de início da oferta |
| Formato bruto | CSV por ano de início da oferta, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; separador vírgula de 2013 a 2020 e ponto e vírgula de 2021 em diante; quatro layouts de colunas conforme o período |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 35 |
| Unidades de medida | `ano_inicio_oferta`: ano; `quantidade_cadastrados`: alunos; `quantidade_ingressantes`: alunos; `quantidade_cursando`: alunos; `quantidade_matriculados`: alunos; `quantidade_desvinculados`: alunos; `quantidade_desistentes`: alunos; `quantidade_falecidos`: alunos; `quantidade_formados`: alunos; `quantidade_trancados`: alunos; `quantidade_retidos_tcc`: alunos; `quantidade_transferidos`: alunos; `quantidade_nao_concluintes`: alunos; `quantidade_matriculas_canceladas`: alunos; `quantidade_nao_matriculados_semestre`: alunos |
| Dados pessoais | `email_polo` (e-mail de contato do polo (parte dos endereços é de provedores gratuitos e pode ser de uma pessoa)); `telefone_polo` (telefone de contato do polo (pode ser de uma pessoa)) |
| Eras | 2013-01: Layout A (23 colunas, separador vírgula): só o nome da instituição, sem a sigla; sem a marca de formação de professores e sem as matrículas canceladas; contagens de cadastrados, em curso, desvinculados, falecidos, formados, trancados, desistentes, retidos no TCC, transferidos e não concluintes; 2017-01: Layout B (26 colunas, vírgula): acrescenta SG_INSTITUICAO_ENSINO, ST_FORMACAO_PROFESSORES (SIM e NÃO) e QT_MATRICULA_CANCELADA; 2021-01: Layout C (26 colunas): as mesmas colunas do layout B, com o separador ponto e vírgula; 2024-01: Layout D (33 colunas): acrescenta endereço, bairro, telefone e e-mail do polo; QT_CADASTRADOS e QT_CURSANDO deixam de existir e entram QT_INGRESSANTES, QT_MATRICULADOS e QT_NAO_MATRICULADO_SEMESTRE; as contagens de formados, trancados e retidos no TCC passam ao plural nos cabeçalhos; a marca de formação de professores passa a S e N |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.6.4 |

## Origem e coleta

- O fetcher baixa os CSVs dos pacotes "Programa Universidade Aberta do Brasil (UAB)" do portal de dados abertos da CAPES, **descobertos pelo tema** no CKAN (grupo `programa-universidade-aberta-do-brasil-uab`): 2013 a 2016, 2017 a 2020, 2021 a 2022 e 2023 a 2025. Uma era nova que a CAPES publicar no tema entra na coleta sem mudança no fetcher. Cada pacote traz um CSV e um XLSX por ano de início da oferta; o fetcher usa o CSV.
- **Os quatro pacotes são eras do mesmo conjunto**, não conjuntos diferentes: o recorte é o mesmo (instituição, curso, polo e contagem de alunos) e os arquivos mudam só de layout. Por isso são um dataset. O texto do metadado diz que os dados "apresentam as instituições públicas de Educação Superior participantes do Programa UAB, os cursos que elas ofertaram, os municípios atendidos e o quantitativo de alunos", mas não há três tabelas: instituição, curso e alunos vêm juntos em cada linha.
- No bruto, cada ano é `ofertas-uab_<AAAA>@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`) ou, sem ela, a data do CKAN, e `AAAA` é o primeiro ano do recurso (o ano de início das ofertas do arquivo).
- Este é o tema "Programa Universidade Aberta do Brasil (UAB)" do portal. Ele não se confunde com o tema "Bolsistas da Universidade Aberta do Brasil (UAB)", de onde sai o `bolsistas-uab`; o texto do metadado dos dois é parecido, mas os dados são outros.
- O metadado oficial (PDF e catálogo `metadados.capes.gov.br`) traz a lista de variáveis de cada era. Os nomes de contagem que ele usa diferem em parte dos cabeçalhos dos CSVs (`QT_CADASTRADO` no metadado e `QT_CADASTRADOS` no arquivo, por exemplo); o contrato aceita as duas formas.

## Conteúdo

- Unidade de análise: uma oferta (instituição, curso, polo) entre as que começaram em `ano_inicio_oferta`. A fonte não traz um identificador da oferta: a mesma instituição, curso e polo aparecem em mais de uma linha (em 2025, em 526 das 4.891 linhas a combinação de ano, instituição, tipo e nome do curso, polo e situação da oferta se repete, com contagens diferentes), então nenhuma chave é declarada.
- Cobertura real: 2013 a 2025, 13 arquivos, 24.240 linhas. Linhas por ano de início da oferta: 1.607 (2013), 2.624 (2014), 896 (2015), 718 (2016), 3.789 (2017), 1.039 (2018), 528 (2019), 1.310 (2020), 1.065 (2021), 1.006 (2022), 2.481 (2023), 2.286 (2024) e 4.891 (2025). Cada arquivo traz um só ano de início.
- Entidades: 174 nomes de instituição, 802 combinações de tipo e nome de curso, 1.045 polos (código) em 943 municípios.
- Tipos de curso: Licenciatura (10.803 linhas), Especialização (10.415), Bacharelado (1.674), Tecnológico (1.030), Aperfeiçoamento (185, só em 2013 a 2016, 2018 e 2019) e Extensão (133, em 2013, 2014, 2024 e 2025).
- Situação da oferta: Ativa (14.561), Concluída (8.035), A ser concluída (1.602), Cancelada (36) e A ser iniciada (6). Situação do polo: Ativo (23.963), Inativo (238), Desligado (36) e Provisório (3, só em 2025).
- Layouts: quatro (veja as eras no cabeçalho). A coluna que o layout não traz não é gravada no Parquet daquele ano; lida com união por nome, vem nula.
- Valores vazios: 5 ofertas em 2013 a 2015, 79 em 2017 a 2023 e 510 em 2024 e 2025 vêm sem nenhuma contagem (todas as `quantidade_*` nulas); a região e a UF da instituição vêm vazias em 4 linhas de 2022, 42 de 2023 e 23 de 2024. Nenhuma contagem é negativa.

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/ofertas-uab.columns.toml`): nome no lake, nome na fonte (os de todas as eras), tipo, descrição e unidade. As descrições seguem a lista de variáveis do metadado oficial; o que vai além dele (interpretação dos valores) está marcado como deduzido. A coluna "Período" vem do esquema de referência, gerado de uma conversão de teste dos 13 arquivos, e mostra os anos em que cada coluna existe.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano_inicio_oferta` | `AN_INICIO_OFERTA` | inteiro | Ano de início da oferta do curso (quatro dígitos). Cada arquivo da fonte traz um só ano de início, e é ele que define a partição `ano` do lake: o arquivo de 2024 reúne as ofertas que começaram em 2024, não os dados de 2024 de ofertas antigas. O ano de início não é o ano em que os números de alunos foram apurados (a fonte não diz quando). | ano | 2013 a 2025 |
| `nome_regiao_ies` | `NM_REGIAO` | texto | Nome da região do país onde fica a instituição de ensino superior (IES) que oferta o curso (Centro-Oeste, Nordeste, Norte, Sudeste ou Sul). Vem vazio em algumas linhas de 2022 a 2024 (4 em 2022, 42 em 2023, 23 em 2024). | — | 2013 a 2025 |
| `sigla_uf_ies` | `SG_UF` | texto | Sigla da unidade da federação da IES que oferta o curso, com 2 letras. Vem vazia nas mesmas linhas em que a região da IES vem vazia. | — | 2013 a 2025 |
| `sigla_ies` | `SG_INSTITUICAO_ENSINO` | texto | Sigla da IES que oferta o curso. Não existe nos arquivos de 2013 a 2016 (só o nome). | — | 2017 a 2025 |
| `nome_ies` | `NM_IES` | texto | Nome da IES que oferta o curso. | — | 2013 a 2025 |
| `tipo_curso` | `DS_TIPO_CURSO` | texto | Tipo do curso: Licenciatura, Bacharelado, Especialização, Tecnológico, Aperfeiçoamento (2013 a 2016, 2018 e 2019) e Extensão (2013, 2014, 2024 e 2025). | — | 2013 a 2025 |
| `nome_curso` | `NM_CURSO` | texto | Nome do curso, em maiúsculas, com acento em alguns arquivos e sem acento em outros. | — | 2013 a 2025 |
| `formacao_professores` | `ST_FORMACAO_PROFESSORES` | lógico | Verdadeiro quando o curso é da área de formação de professores, segundo o metadado oficial (Situação do curso em relação à área de formação de professores). A fonte grava SIM e NÃO de 2017 a 2023 e S e N de 2024 em diante. Não existe nos arquivos de 2013 a 2016. | — | 2017 a 2025 |
| `situacao_oferta` | `NM_SITUACAO_OFERTA` | texto | Situação da oferta do curso na data da apuração: Ativa, Concluída, A ser concluída, A ser iniciada ou Cancelada (nem todos os valores existem em todos os arquivos). | — | 2013 a 2025 |
| `codigo_polo` | `ID_POLO` | texto | Identificação do polo de apoio presencial UAB (número do cadastro do programa), guardada como texto, como os demais códigos. O mesmo polo aparece em várias linhas (uma por curso ofertado nele). | — | 2013 a 2025 |
| `sigla_regiao_polo` | `SG_REGIAO_POLO` | texto | Sigla da região do país onde fica o polo (N, NE, CO, SE ou S). | — | 2013 a 2025 |
| `sigla_uf_polo` | `SG_UF_POLO` | texto | Sigla da unidade da federação do polo, com 2 letras. | — | 2013 a 2025 |
| `situacao_polo` | `NM_SITUACAO_POLO` | texto | Situação do polo: Ativo, Inativo, Desligado ou, só no arquivo de 2025, Provisório (nem todos os valores existem em todos os arquivos). | — | 2013 a 2025 |
| `nome_polo` | `NM_POLO` | texto | Nome do polo, em geral o município seguido do bairro ou da unidade (município e UF, seguidos do bairro ou da unidade). | — | 2013 a 2025 |
| `nome_municipio_polo` | `NM_MUNICIPIO_POLO` | texto | Nome do município do polo. | — | 2013 a 2025 |
| `endereco_polo` | `DS_ENDERECO_POLO` | texto | Endereço (logradouro) do polo. Só existe de 2024 em diante. | — | 2024 a 2025 |
| `numero_endereco_polo` | `NR_ENDERECO_POLO` | texto | Número do endereço do polo, em texto (pode ser S/N ou ter letras). Só existe de 2024 em diante. | — | 2024 a 2025 |
| `nome_bairro_polo` | `NM_BAIRRO_POLO` | texto | Bairro do polo. Só existe de 2024 em diante. | — | 2024 a 2025 |
| `ddd_polo` | `NR_DDD_POLO` | texto | DDD do telefone do polo, em texto. Só existe de 2024 em diante. | — | 2024 a 2025 |
| `telefone_polo` | `NR_TELEFONE_POLO` | texto | Telefone de contato do polo, em texto e sem máscara. Só existe de 2024 em diante; é contato institucional do polo, mas pode ser de uma pessoa. | — | 2024 a 2025 |
| `email_polo` | `DS_EMAIL_POLO` | texto | E-mail de contato do polo. Só existe de 2024 em diante; boa parte dos endereços é de provedores gratuitos (gmail.com, hotmail.com, yahoo.com.br), então pode ser de uma pessoa, e não da instituição. | — | 2024 a 2025 |
| `quantidade_cadastrados` | `QT_CADASTRADOS` / `QT_CADASTRADO` | inteiro | Quantitativo de alunos cadastrados na oferta (matriculados nos cursos do programa e cadastrados no SisUAB, segundo o metadado oficial). Só existe de 2013 a 2023; de 2024 em diante a fonte traz `quantidade_ingressantes`, que não se deve somar a esta sem conferir (veja os cuidados de uso). | alunos | 2013 a 2023 |
| `quantidade_ingressantes` | `QT_INGRESSANTES` | inteiro | Quantitativo de alunos ingressantes na oferta (segundo o metadado oficial de 2023 a 2025). Só existe de 2024 em diante. | alunos | 2024 a 2025 |
| `quantidade_cursando` | `QT_CURSANDO` | inteiro | Quantitativo de alunos em curso na oferta (matriculados no semestre vigente e que cumprem as atividades obrigatórias, segundo o metadado oficial). Só existe de 2013 a 2023. | alunos | 2013 a 2023 |
| `quantidade_matriculados` | `QT_MATRICULADOS` | inteiro | Quantitativo de alunos matriculados na oferta (segundo o metadado oficial de 2023 a 2025, com o mesmo código de variável que a coluna de alunos em curso dos arquivos anteriores). Só existe de 2024 em diante, e não é comparável: vem vazia em todas as linhas de 2024 e, em 2025, é igual a `quantidade_ingressantes` em todas as linhas. | alunos | 2024 a 2025 |
| `quantidade_desvinculados` | `QT_DESVINCULADO` | inteiro | Quantitativo de alunos desvinculados: desistentes que oficializaram a desistência junto à instituição ofertante. | alunos | 2013 a 2025 |
| `quantidade_desistentes` | `QT_DESISTENTE` | inteiro | Quantitativo de alunos desistentes que não oficializaram a desistência junto à instituição ofertante. | alunos | 2013 a 2025 |
| `quantidade_falecidos` | `QT_FALECIDO` | inteiro | Quantitativo de alunos que faleceram enquanto eram alunos efetivos do curso. | alunos | 2013 a 2025 |
| `quantidade_formados` | `QT_FORMADO` / `QT_FORMADOS` | inteiro | Quantitativo de alunos que concluíram o curso e foram diplomados. O cabeçalho é QT_FORMADO até 2023 e QT_FORMADOS de 2024 em diante. | alunos | 2013 a 2025 |
| `quantidade_trancados` | `QT_TRANCADO` / `QT_TRANCADOS` | inteiro | Quantitativo de alunos que solicitaram trancamento de matrícula. O cabeçalho é QT_TRANCADO até 2023 e QT_TRANCADOS de 2024 em diante. | alunos | 2013 a 2025 |
| `quantidade_retidos_tcc` | `QT_RETIDO_TCC` / `QT_RETIDOS_TCC` | inteiro | Quantitativo de alunos que não concluíram o trabalho final de curso, exigido para a conclusão, e por isso não foram diplomados. O cabeçalho é QT_RETIDO_TCC até 2023 e QT_RETIDOS_TCC de 2024 em diante. | alunos | 2013 a 2025 |
| `quantidade_transferidos` | `QT_TRANSFERIDO` | inteiro | Quantitativo de alunos que pediram transferência de curso ou de polo, ou foram transferidos pela instituição. | alunos | 2013 a 2025 |
| `quantidade_nao_concluintes` | `QT_NAO_CONCLUINTE` | inteiro | Quantitativo de alunos que, um ano depois do prazo regular do curso, ainda aguardam a indicação definitiva de situação (segundo o metadado oficial). Em 2025 o total é muito maior que nos anos anteriores. | alunos | 2013 a 2025 |
| `quantidade_matriculas_canceladas` | `QT_MATRICULA_CANCELADA` | inteiro | Quantitativo de alunos com a matrícula cancelada. Só existe de 2017 em diante. | alunos | 2017 a 2025 |
| `quantidade_nao_matriculados_semestre` | `QT_NAO_MATRICULADO_SEMESTRE` | inteiro | Quantitativo de alunos não matriculados no semestre vigente (segundo o metadado oficial). Só existe de 2024 em diante, e é igual a `quantidade_matriculas_canceladas` em todas as linhas de 2024 e 2025. | alunos | 2024 a 2025 |

## No lake

- Dataset `capes/ofertas-uab`, particionado por `ano`, um Parquet por arquivo de origem e ano.
- O Parquet é tipado (veja a tabela Variáveis): `ano_inicio_oferta` é inteiro, as contagens (`quantidade_*`) são `int64`, `formacao_professores` é lógico (SIM e S viram verdadeiro; NÃO, NAO e N, falso) e o resto é texto, inclusive os códigos (o código do polo é texto) e o telefone.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252 (todos os arquivos conferidos caíram no segundo caso). O separador (vírgula ou ponto e vírgula) é detectado pelo cabeçalho.
- Os nomes e os tipos vêm do contrato de colunas do fetcher, que guarda os nomes da fonte de todos os layouts: `QT_FORMADO` e `QT_FORMADOS` dão `quantidade_formados`, e o mesmo para trancados e retidos no TCC. **Duas contagens trocam de nome e de definição em 2024 e ficam em colunas separadas**: `quantidade_cadastrados` (até 2023) e `quantidade_ingressantes` (de 2024), `quantidade_cursando` (até 2023) e `quantidade_matriculados` (de 2024). Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome dela na mensagem, até o contrato declará-la.
- A partição `ano` vem da coluna do ano de início da oferta (`AN_INICIO_OFERTA`) de cada linha; o Parquet mantém a coluna `ano_inicio_oferta`, igual à partição. Linha sem ano vai para a partição de quarentena (`ano=__HIVE_DEFAULT_PARTITION__`); um ano que não é número derruba a conversão do arquivo.
- Contagem vazia vira nulo, não zero. O que a fonte publica (nomes, endereço, telefone e e-mail do polo) é gravado como veio; o lake não filtra nem mascara nada.
- O esquema de referência (`ofertas-uab.schema.json`) tem 35 colunas, gerado de uma conversão de teste dos 13 arquivos (os quatro layouts).
- `formacao_professores` só aceita `SIM`, `NÃO`, `S`, `N` (ou vazio): outro valor derruba a conversão do arquivo, com o valor na mensagem, em vez de virar nulo.

## Cuidados de uso

- **O ano é o de início da oferta, não o da apuração.** Cada arquivo traz as ofertas que começaram em um ano, com a contagem de alunos no momento em que a CAPES gerou aquele arquivo (os arquivos foram gerados em datas diferentes: setembro de 2019 para 2013 a 2016, maio de 2021 para 2017 a 2020, julho de 2023 para 2021 e 2022, julho de 2024 para 2023, outubro de 2025 para 2024 e outubro de 2026 para 2025, segundo o nome dos recursos). Os números de anos diferentes não são o retrato de uma mesma data (deduzido: o metadado não diz a data de apuração).
- **As contagens de 2024 em diante não são comparáveis às anteriores.** `quantidade_ingressantes` substitui `quantidade_cadastrados` com outro nome e outra definição no metadado, e `quantidade_matriculados` entra no lugar de `quantidade_cursando` com o mesmo código de variável no metadado, mas os valores não seguem: em 2024 `quantidade_matriculados` vem vazia em todas as linhas e, em 2025, é igual a `quantidade_ingressantes` em todas as 4.404 linhas com contagem. Não some nem compare essas colunas entre eras sem conferir; por isso o fetcher não as junta.
- **`quantidade_nao_matriculados_semestre` repete `quantidade_matriculas_canceladas`.** Em 2024 e 2025 as duas são iguais em todas as linhas (2.263 em 2024; 4.404 em 2025).
- **`quantidade_nao_concluintes` de 2025 é de outra ordem.** A soma passa de 112 mil em 2025, contra 8 mil em 2024 e de zero a 12 mil (2014) nos anos de 2013 a 2023; confira antes de comparar anos.
- **Linhas repetidas.** Há linhas totalmente iguais em 2014 (2), 2017 (2), 2024 (2) e 2025 (155); remova-as com `unique()` antes de somar contagens.
- **Sem chave.** A mesma combinação de instituição, curso e polo aparece em mais de uma linha, com contagens diferentes, e a fonte não traz identificador da oferta. Não use `(nome_ies, nome_curso, codigo_polo)` como chave.
- **O nome do polo muda, o código não.** 206 dos 1.045 códigos de polo aparecem com mais de um nome (por exemplo, o mesmo município com bairros ou unidades diferentes em anos diferentes). Use `codigo_polo` para juntar, e o nome só para exibir. O nome da instituição também varia entre eras (174 nomes); para a instituição, `sigla_ies` só existe de 2017 em diante.
- **Dado pessoal possível no contato do polo.** De 2024 em diante, `email_polo` e `telefone_polo` são o contato do polo. Cerca de 610 dos 1.040 endereços de e-mail distintos são de provedores gratuitos (gmail, hotmail, yahoo, outlook), então podem ser de uma pessoa, e não da instituição. O lake os espelha sem mascarar.
- **Nomes de região e UF vazios.** Em algumas linhas de 2022 a 2024 a região e a UF da instituição vêm vazias (nulas no lake); a UF do polo (`sigla_uf_polo`) está sempre preenchida.
- **Tamanho.** Os 13 arquivos brutos somam cerca de 5 MB e o lake, 0,8 MB em Parquet.

## Exemplos

Alunos formados por tipo de curso e ano de início da oferta, sem as linhas repetidas:

```python
import polars as pl

formados = (
    pl.scan_parquet(
        "lake/capes/ofertas-uab/ano=*/*.parquet",
        hive_partitioning=True,
        missing_columns="insert",
        extra_columns="ignore",
    )
    .unique()
    .group_by("ano", "tipo_curso")
    .agg(pl.col("quantidade_formados").sum().alias("formados"))
    .sort("ano", "tipo_curso")
    .collect()
)
```

## Referências

- Pacote 2023 a 2025: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-programa-universidade-aberta-do-brasil-uab
- Pacote 2021 a 2022: https://dadosabertos.capes.gov.br/dataset/2021-a-2022-programa-universidade-aberta-do-brasil-uab
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-a-2020-programa-universidade-aberta-do-brasil-uab
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/programa-universidade-aberta-do-brasil-uab-2013-a-2016
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/330 (2023 a 2025), https://metadados.capes.gov.br/index.php/catalog/260 (2021 a 2022), https://metadados.capes.gov.br/index.php/catalog/214 (2017 a 2020) e https://metadados.capes.gov.br/index.php/catalog/156 (2013 a 2016)
