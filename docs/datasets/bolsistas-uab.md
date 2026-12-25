---
dataset:
  id: bolsistas-uab
  fonte: capes
  titulo: Bolsistas da Universidade Aberta do Brasil (UAB)
  resumo: Pagamentos mensais de bolsas aos bolsistas do programa Universidade Aberta do Brasil (tutores, professores formadores, coordenadores), por instituição, modalidade de pagamento e mês de referência, de 2013 a 2024.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Educação a Distância (DED)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes de bolsistas da UAB no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: por ano-base, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência
  cobertura: {inicio: "2013", fim: em-curso}
  unidade: o pagamento de bolsa de um bolsista da UAB em um mês de referência
  granularidade: {espacial: "instituição de ensino superior (e UF, de 2024 em diante)", temporal: mês de referência do pagamento}
  formato_bruto: "CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; quatro layouts de colunas conforme o período"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 19}
  unidades_de_medida:
    ano: ano
    mes: mês (1 a 12)
    ano_inicio_bolsa: ano
    mes_inicio_bolsa: mês (1 a 12)
    ano_fim_bolsa: ano
    mes_fim_bolsa: mês (1 a 12)
    valor_pagamento: R$
  dados_pessoais:
    - {coluna: nome_bolsista, categoria: nome}
    - {coluna: cpf_bolsista, categoria: "CPF do bolsista, parcialmente mascarado pela fonte (***.999.999-**)"}
  eras:
    - {desde: "2013-01", mudanca: "Layout A (11 colunas): sem a sigla da instituição; CPF em CPF_BOLSISTA; modalidade TUTOR única (2013 a 2015); 15 códigos de modalidade, de 1 a 242"}
    - {desde: "2016-01", mudanca: "Os códigos de modalidade são renumerados (7 códigos, de 218 a 257 em 2016 e a 269 em 2017 a 2020); o código não é comparável entre eras"}
    - {desde: "2017-01", mudanca: "Layout B (12 colunas): acrescenta SG_ENTIDADE_ENSINO (sigla da instituição); TUTOR se divide em TUTOR A DISTÂNCIA e TUTOR PRESENCIAL"}
    - {desde: "2021-01", mudanca: "Layout C (12 colunas): o CPF passa a NR_CPF_BOLSISTA; o mês de referência vem sem zero à esquerda (3 em vez de 03) em 2021 e 2022; os códigos voltam a ser numerados de 1 a 111 (14 modalidades), com PROFESSOR FORMADOR I e II, PROFESSOR CONTEUDISTA I e II, ASSISTENTE A DOCÊNCIA e variantes de coordenadoria"}
    - {desde: "2024-01", mudanca: "Layout D (20 colunas): acrescenta programa, nível, UF e o início e o fim da vinculação; o CPF passa a NR_DOCUMENTO_BOLSISTA; o valor da bolsa vem com quatro casas decimais; o arquivo de 2023 usa o layout B de novo (com CPF_BOLSISTA e mês com dois dígitos)"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# Bolsistas da Universidade Aberta do Brasil (UAB)

## Resumo

Registro dos pagamentos de bolsas do programa Universidade Aberta do Brasil (UAB), de educação superior a distância, a quem atua nele (tutores, professores formadores, professores conteudistas, coordenadores de curso, de polo e de tutoria, assistentes). Cada linha é o pagamento a um bolsista em um mês, com a instituição de ensino superior, a modalidade de pagamento e o valor em reais. A CAPES o extrai do Sistema de Gestão de Bolsas (SGB) e o publica por ano-base. Serve para medir o volume de bolsas pagas por ano, instituição e modalidade.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/bolsistas-uab` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Educação a Distância (DED) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes de bolsistas da UAB no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | por ano-base, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência |
| Cobertura | 2013 a em-curso |
| Unidade (uma linha) | o pagamento de bolsa de um bolsista da UAB em um mês de referência |
| Granularidade | espacial: instituição de ensino superior (e UF, de 2024 em diante); temporal: mês de referência do pagamento |
| Formato bruto | CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho; quatro layouts de colunas conforme o período |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 19 |
| Unidades de medida | `ano`: ano; `mes`: mês (1 a 12); `ano_inicio_bolsa`: ano; `mes_inicio_bolsa`: mês (1 a 12); `ano_fim_bolsa`: ano; `mes_fim_bolsa`: mês (1 a 12); `valor_pagamento`: R$ |
| Dados pessoais | `nome_bolsista` (nome); `cpf_bolsista` (CPF do bolsista, parcialmente mascarado pela fonte (***.999.999-**)) |
| Eras | 2013-01: Layout A (11 colunas): sem a sigla da instituição; CPF em CPF_BOLSISTA; modalidade TUTOR única (2013 a 2015); 15 códigos de modalidade, de 1 a 242; 2016-01: Os códigos de modalidade são renumerados (7 códigos, de 218 a 257 em 2016 e a 269 em 2017 a 2020); o código não é comparável entre eras; 2017-01: Layout B (12 colunas): acrescenta SG_ENTIDADE_ENSINO (sigla da instituição); TUTOR se divide em TUTOR A DISTÂNCIA e TUTOR PRESENCIAL; 2021-01: Layout C (12 colunas): o CPF passa a NR_CPF_BOLSISTA; o mês de referência vem sem zero à esquerda (3 em vez de 03) em 2021 e 2022; os códigos voltam a ser numerados de 1 a 111 (14 modalidades), com PROFESSOR FORMADOR I e II, PROFESSOR CONTEUDISTA I e II, ASSISTENTE A DOCÊNCIA e variantes de coordenadoria; 2024-01: Layout D (20 colunas): acrescenta programa, nível, UF e o início e o fim da vinculação; o CPF passa a NR_DOCUMENTO_BOLSISTA; o valor da bolsa vem com quatro casas decimais; o arquivo de 2023 usa o layout B de novo (com CPF_BOLSISTA e mês com dois dígitos) |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- O fetcher baixa os CSVs dos pacotes "Bolsistas da Universidade Aberta do Brasil (UAB)" do portal de dados abertos da CAPES, **descobertos pelo tema** no CKAN (grupo `indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes`): 2013 a 2016, 2017 a 2020, 2021 a 2022 e 2023 a 2025. Uma era nova que a CAPES publicar no tema entra na coleta sem mudança no fetcher. Cada pacote traz um CSV e um XLSX por ano-base; o fetcher usa o CSV.
- No bruto, cada ano é `bolsistas-uab_<AAAA>@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`) ou, sem ela, a data do CKAN. O ano do nome é o primeiro ano do recurso (o do ano-base).
- **O CSV de 2025 não é de bolsistas da UAB.** O pacote 2023 a 2025 publica três CSVs: 2023, 2024 e "2025-2026". O terceiro (`br-capes-bolsas-proeb-2025-2026-10-01.csv`, 38.580 linhas) tem o nome e as colunas dos bolsistas do ProEB (mestrados profissionais em rede nacional: PROFMAT, PROFLETRAS, PROFHISTORIA e outros, nível MESTRADO PROFISSIONAL), não da UAB. O fetcher o deixa fora da coleta deste dataset, para não misturar os dois conjuntos, e o coleta no dataset [`bolsistas-proeb`](bolsistas-proeb.md): **não há dado de 2025 da UAB na fonte (conferido em 2026-12-25)**. Quando a CAPES publicar o arquivo certo, ele entra aqui sozinho.
- O metadado oficial dos pacotes (PDF e catálogo `metadados.capes.gov.br`) descreve as instituições, cursos e municípios do programa, e não os pagamentos; só a lista de variáveis fala de bolsa. O dicionário abaixo foi conferido contra essa lista e contra os dados.

## Conteúdo

- Unidade de análise: o pagamento de uma bolsa a um bolsista (`nome_bolsista`, `cpf_bolsista` mascarado) em um mês (`ano`, `mes`). De 2013 a 2022 não há linha repetida: `(cpf_bolsista, nome_bolsista, mes)` é único em cada arquivo conferido (2013, 2018 e 2022). Em 2024 há 7 linhas totalmente repetidas e 9 repetições de `(cpf_bolsista, nome_bolsista, mes)`, e nenhuma chave é declarada.
- Cobertura real: 2013 a 2024, 12 arquivos, 2.188.637 linhas. Linhas por ano-base: 270.252 (2013), 293.842 (2014), 284.403 (2015), 168.539 (2016), 176.581 (2017), 206.336 (2018), 162.518 (2019), 126.042 (2020), 134.946 (2021), 107.957 (2022), 116.986 (2023) e 140.235 (2024). O mês de referência cobre os 12 meses em todos os anos.
- Valores pagos por ano (soma de `valor_pagamento`): de R$ 109,5 milhões (2022) a R$ 276,3 milhões (2014). Todos em reais (`moeda` é sempre `R$`).
- Layouts: quatro (veja as eras no cabeçalho). A coluna que o layout não traz não é gravada no Parquet daquele ano.

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/bolsistas-uab.columns.toml`): nome no lake, nome na fonte (os de todas as eras), tipo, descrição e unidade. As descrições seguem a lista de variáveis do metadado oficial, que só traz o nome de cada variável; o que vai além dele (interpretação dos valores) está marcado como deduzido. A coluna "Período" vem do esquema de referência, gerado de uma conversão de teste dos 12 arquivos, e mostra os anos em que cada coluna existe. `ano` é a partição do lake e não é gravada no Parquet.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano` | `AN_REFERENCIA` | inteiro | Ano de referência, com quatro dígitos; é o ano do pagamento da bolsa (deduzido: o metadado oficial só diz Ano de referência, e o arquivo de cada ano-base traz um só valor). É a origem da partição `ano` do lake: o Parquet não repete a coluna, o valor está no caminho (`ano=AAAA`) e na coluna `ano` de quem lê o dataset. | ano | — |
| `mes` | `ME_REFERENCIA` | inteiro | Mês de referência (do pagamento, como em `ano`), de 1 a 12. A fonte grava com zero à esquerda (03) ou sem (3), conforme o arquivo; no lake é sempre inteiro. | mês (1 a 12) | 2013 a 2024 |
| `nome_bolsista` | `NM_BOLSISTA` | texto | Nome completo do bolsista (pessoa física), em maiúsculas, como a fonte publica. | — | 2013 a 2024 |
| `cpf_bolsista` | `CPF_BOLSISTA` / `NR_CPF_BOLSISTA` / `NR_DOCUMENTO_BOLSISTA` | texto | CPF do bolsista, parcialmente mascarado pela fonte (formato ***.999.999-**: só os seis dígitos do meio). O cabeçalho muda por era: CPF_BOLSISTA (2013 a 2020 e 2023), NR_CPF_BOLSISTA (2021 e 2022) e NR_DOCUMENTO_BOLSISTA (2024 em diante). O valor é mantido como veio. | — | 2013 a 2024 |
| `nome_ies` | `NM_ENTIDADE_ENSINO` | texto | Nome da instituição de ensino superior (IES) a que o bolsista está vinculado. | — | 2013 a 2024 |
| `sigla_ies` | `SG_ENTIDADE_ENSINO` | texto | Sigla da instituição de ensino superior. Não existe nos arquivos de 2013 a 2016. | — | 2017 a 2024 |
| `sigla_uf` | `SG_UF` | texto | Sigla da unidade da federação, com 2 letras. Só existe de 2024 em diante; o metadado oficial não diz a que se refere (a instituição ou o polo), e o nome sugere a UF da instituição. | — | 2024 |
| `sigla_programa` | `SG_PROGRAMA` | texto | Sigla do programa de fomento da bolsa; nos arquivos conferidos de 2024 em diante vale sempre UAB. Não existe nos arquivos anteriores. | — | 2024 |
| `sigla_nivel` | `SG_NIVEL` | texto | Nível do curso a que a bolsa se vincula (por exemplo, LICENCIATURA, ESPECIALIZAÇÃO, BACHARELADO, TECNÓLOGO, POLO; NI quando não informado). Interpretação deduzida dos valores: o metadado oficial não define a variável. Só existe de 2024 em diante. | — | 2024 |
| `nome_nivel` | `NM_NIVEL` | texto | Função do bolsista no programa (por exemplo, TUTOR, PROFESSOR FORMADOR, COORDENADORIA DE CURSO, COORDENADOR DE PÓLO). Interpretação deduzida dos valores, que repetem as modalidades de pagamento agrupadas. Só existe de 2024 em diante. | — | 2024 |
| `ano_inicio_bolsa` | `AN_INICIO_BOLSA` | inteiro | Ano de início da vinculação do bolsista (segundo o metadado oficial). Só existe de 2024 em diante. Pode ser anterior ao ano de referência (vínculos antigos que seguem pagos). | ano | 2024 |
| `mes_inicio_bolsa` | `ME_INICIO_BOLSA` | inteiro | Mês de início da vinculação do bolsista, de 1 a 12. Só existe de 2024 em diante. | mês (1 a 12) | 2024 |
| `ano_fim_bolsa` | `AN_FIM_BOLSA` | inteiro | Ano de fim da vinculação do bolsista, segundo o metadado oficial; os valores vão até 2030, então é o fim previsto. Só existe de 2024 em diante; pode ser posterior ao ano de referência. | ano | 2024 |
| `mes_fim_bolsa` | `ME_FIM_BOLSA` | inteiro | Mês de fim (previsto) da vinculação do bolsista, de 1 a 12. Só existe de 2024 em diante. | mês (1 a 12) | 2024 |
| `sigla_diretoria` | `SG_DIRETORIA` | texto | Sigla da diretoria da CAPES responsável pelo programa; nos arquivos conferidos vale sempre DED (Diretoria de Educação a Distância, segundo o metadado oficial). | — | 2013 a 2024 |
| `sigla_sistema_origem` | `SG_SISTEMA_ORIGEM` | texto | Sigla do sistema de onde o registro vem; nos arquivos conferidos vale sempre SGB (Sistema de Gestão de Bolsas, deduzido: o metadado oficial não expande a sigla). | — | 2013 a 2024 |
| `codigo_modalidade_sgb` | `CD_MODALIDADE_SGB` | texto | Código da modalidade de pagamento no Sistema de Gestão de Bolsas. O código muda de significado entre as eras (o mesmo texto de modalidade tem códigos diferentes em 2013 a 2016, 2017 a 2020 e 2021 em diante); use `modalidade_pagamento` para o nome. Guardado como texto, como os demais códigos. | — | 2013 a 2024 |
| `modalidade_pagamento` | `DS_MODALIDADE_PAGAMENTO` | texto | Descrição da modalidade de pagamento da bolsa (por exemplo, TUTOR A DISTÂNCIA, PROFESSOR FORMADOR I, COORDENADORIA DE POLO). A lista de modalidades muda entre as eras: TUTOR (2013 a 2016) se divide em TUTOR A DISTÂNCIA e TUTOR PRESENCIAL (2017 em diante), e há variantes com e sem algarismo romano (PROFESSOR FORMADOR e PROFESSOR FORMADOR I). | — | 2013 a 2024 |
| `moeda` | `CD_MOEDA` | texto | Símbolo da moeda do valor pago; nos arquivos conferidos vale sempre R$ (reais). | — | 2013 a 2024 |
| `valor_pagamento` | `VL_BOLSISTA_PAGAMENTO` | decimal | Valor pago ao bolsista no mês de referência, na moeda de `moeda` (R$). A fonte grava inteiro (1100) ou com quatro casas (2100.0000); os valores conferidos são os da tabela de valores da bolsa (por exemplo, 765, 1100, 1300, 1850). O metadado oficial não diz se é valor bruto ou líquido nem se é o pago ou o devido. | R$ | 2013 a 2024 |

## No lake

- Dataset `capes/bolsistas-uab`, particionado por `ano`, um Parquet por arquivo de origem e ano.
- O Parquet é tipado (veja a tabela Variáveis): `ano`, `mes` e as colunas de início e fim da vinculação são inteiros, `valor_pagamento` é decimal com duas casas (`decimal(18,2)`, em reais; a fonte grava `1100` ou `2100.0000`); o resto é texto, inclusive os códigos.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252 (todos os arquivos conferidos caíram no segundo caso).
- Os nomes e os tipos vêm do contrato de colunas do fetcher, que guarda os nomes da fonte de todos os layouts: `CPF_BOLSISTA`, `NR_CPF_BOLSISTA` e `NR_DOCUMENTO_BOLSISTA` dão `cpf_bolsista`. Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome dela na mensagem, até o contrato declará-la; o mesmo vale para um arquivo sem uma coluna que todos os layouts trazem (por exemplo `CPF_BOLSISTA` ou `VL_BOLSISTA_PAGAMENTO`).
- A partição `ano` vem da coluna do ano de referência (`AN_REFERENCIA`) de cada linha, e a coluna `ano` do contrato é a própria partição: o Parquet não a repete. Linha sem ano vai para a partição de quarentena (`ano=__HIVE_DEFAULT_PARTITION__`); um ano que não é número derruba a conversão do arquivo.
- O CPF e o nome são gravados como a fonte os publica (o CPF já vem mascarado); o lake não filtra nem mascara mais nada.
- O esquema de referência (`bolsistas-uab.schema.json`) tem 19 colunas, gerado de uma conversão de teste dos 12 arquivos (os quatro layouts).
- `valor_pagamento` não tolera valor que não seja número: uma linha inválida derruba a conversão do arquivo, com o valor na mensagem, em vez de virar nulo.

## Cuidados de uso

- **Não há 2025.** O arquivo "2025" do pacote da UAB é de outro programa (ProEB) e vai para o dataset [`bolsistas-proeb`](bolsistas-proeb.md); os dados da UAB vão até 2024 (conferido em 2026-12-25). Um arquivo do ProEB colocado na pasta `bolsistas-uab/` do bruto (os cabeçalhos são os mesmos) é recusado na conversão, com o programa que ele traz na mensagem: quando o arquivo tem a coluna `SG_PROGRAMA`, todo valor tem de ser `UAB` (vazio é ignorado).
- **O CPF mascarado não identifica a pessoa.** O formato `***.999.999-**` guarda só os seis dígitos do meio; no arquivo de 2013, 783 dos 37.520 valores de `cpf_bolsista` aparecem com mais de um nome. Para contar bolsistas, combine `cpf_bolsista` e `nome_bolsista`; nenhum dos dois sozinho é identificador.
- **Códigos de modalidade não atravessam eras.** `codigo_modalidade_sgb` muda de numeração (1 a 242, 15 códigos, em 2013 a 2015; 218 a 269, 7 códigos, em 2016 a 2020; 1 a 111, 14 códigos, em 2021 a 2023; 1 a 134, 19 códigos, em 2024) e a descrição também muda (TUTOR vira TUTOR A DISTÂNCIA e TUTOR PRESENCIAL; PROFESSOR FORMADOR e PROFESSOR FORMADOR I; COORDENADORIA DE CURSO e COORDENADORIA DE CURSO I). Agrupe por `modalidade_pagamento` e confira as variantes.
- **O valor da bolsa varia com a era.** Os valores de 2013 a 2022 vão de R$ 765 a R$ 1.500; em 2023 aparece R$ 2.100 e, em 2024, nenhuma bolsa abaixo de R$ 1.100 (o valor depende da modalidade). O metadado oficial não diz se `valor_pagamento` é o valor pago ou o devido, nem se é bruto.
- **Início e fim da vinculação** (`ano_inicio_bolsa`, `ano_fim_bolsa`) existem só em 2024. O início vai de 2010 a 2024 e o fim de 2024 a 2030, então o fim é uma previsão, não o término registrado.
- **Duplicidades em 2024.** 7 linhas aparecem duas vezes sem nenhuma diferença; remova-as com `unique()` antes de somar pagamentos de 2024.
- **Tamanho.** Os 12 arquivos brutos somam cerca de 265 MB e o lake, 22 MB em Parquet.

## Exemplos

Valor pago por ano e por modalidade de pagamento, sem as linhas repetidas:

```python
import polars as pl

bolsas = (
    pl.scan_parquet(
        "lake/capes/bolsistas-uab/ano=*/*.parquet",
        hive_partitioning=True,
        missing_columns="insert",
        extra_columns="ignore",
    )
    .unique()
    .group_by("ano", "modalidade_pagamento")
    .agg(pl.col("valor_pagamento").sum().alias("valor_pago_reais"))
    .sort("ano", "modalidade_pagamento")
    .collect()
)
```

## Referências

- Pacote 2023 a 2025: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab
- Pacote 2021 a 2022: https://dadosabertos.capes.gov.br/dataset/2021-a-2022-bolsistas-da-universidade-aberta-do-brasil-uab
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-a-2020-bolsistas-da-universidade-aberta-do-brasil-uab
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/bolsistas-da-universidade-aberta-do-brasil-uab-2013-a-2016
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/318 (2023 a 2025), https://metadados.capes.gov.br/index.php/catalog/259 (2021 a 2022), https://metadados.capes.gov.br/index.php/catalog/224 (2017 a 2020) e https://metadados.capes.gov.br/index.php/catalog/161 (2013 a 2016)
