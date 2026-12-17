---
dataset:
  id: cursos
  fonte: capes
  titulo: Cursos de pós-graduação stricto sensu
  resumo: Cursos (mestrado, doutorado e variantes profissionais) dos programas de pós-graduação stricto sensu do Brasil por ano-base, com programa, instituição, localização, área, conceito e situação.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-cursos-da-pos-graduacao-stricto-sensu-no-brasil
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes de cursos no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial
  cobertura: {inicio: "2013", fim: em-curso}
  unidade: um curso de pós-graduação stricto sensu em um ano-base
  granularidade: {espacial: município sede do programa (com UF e região), temporal: ano-base}
  formato_bruto: "CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho"
  lake: {estado: convertido, particoes: [ano], chave: [ano, codigo_curso], colunas: 28}
  unidades_de_medida:
    ano_base: ano
    ano_inicio_previsto: ano
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-09
  versao_fetcher: 0.3.0
---

# Cursos de pós-graduação stricto sensu

## Resumo

Cadastro anual dos cursos que compõem os programas de pós-graduação stricto sensu: cada programa tem um ou mais cursos (mestrado, doutorado, mestrado profissional, doutorado profissional). Traz o código e o nome do curso, o grau, o conceito, o ano de início previsto e a situação, mais os dados do programa e da instituição. A CAPES o produz a partir da coleta na Plataforma Sucupira. Serve para contar cursos por grau, região e área.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/cursos` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2021-a-2024-cursos-da-pos-graduacao-stricto-sensu-no-brasil |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes de cursos no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial |
| Cobertura | 2013 a em-curso |
| Unidade (uma linha) | um curso de pós-graduação stricto sensu em um ano-base |
| Granularidade | espacial: município sede do programa (com UF e região); temporal: ano-base |
| Formato bruto | CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `codigo_curso` |
| Colunas | 28 |
| Unidades de medida | `ano_base`: ano; `ano_inicio_previsto`: ano |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-09 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- O fetcher baixa os CSVs dos pacotes "Cursos da Pós-Graduação Stricto Sensu do Brasil" do portal de dados abertos da CAPES: 2013 a 2016, 2017 a 2020 e 2021 a 2024. Cada pacote traz um CSV e um XLSX por ano-base; o fetcher usa o CSV.
- No bruto, cada ano é `cursos_<AAAA>@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`), ou, sem ela, a data do CKAN.
- O pacote de 2013 a 2016 publica um CSV por ano-base, com nomes de recurso que terminam em `_2013`, `_2014`, `_2015` e `_2016`; o fetcher usa o sufixo final como ano do arquivo e gera um caminho distinto para cada um. Até a versão 0.2.x o ano era lido do primeiro número do nome do recurso (2013), e os quatro arquivos do pacote eram gravados com o mesmo nome `cursos_2013`; arquivos brutos obtidos assim podem não corresponder ao ano do nome (veja os cuidados de uso).

## Conteúdo

- Unidade de análise: um curso, identificado por `codigo_curso`, em um ano-base.
- Cobertura anunciada pela fonte: 2013 a 2024. Número de cursos, pelo metadado oficial: 7.029 em 2022, 7.299 em 2023 e 7.488 em 2024. Nos arquivos de 2021 e 2024 as linhas são 7.161 e 7.488 (a de 2024 confere com o oficial).
- Cada linha é uma "foto" do curso na última imagem homologada do programa, segundo a fonte.
- Layout: o mesmo cabeçalho de 28 colunas em todos os arquivos conferidos (2013 a 2024); não há quebra de layout.

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/cursos.columns.toml`): nome no lake, nome na fonte (os de todas as eras, quando mudam), tipo, descrição e unidade. As descrições seguem os metadados oficiais da CAPES; onde a fonte não define a variável, a célula diz "não informado pela fonte". Colunas de data e hora ficam como texto (prefixo `texto_`), porque os formatos da fonte (`DDMMMAAAA:HH:MM:SS` e `DD/MM/AAAA HH:MM:SS`) ainda não têm leitor no motor de conversão. A coluna "Período" fica vazia: o esquema de referência vem de um lake de ensaio, que não representa os anos de cada layout; os anos em que cada coluna existe estão na descrição.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano_base` | `AN_BASE` | inteiro | Ano-base das atividades declaradas pelo programa à CAPES, com quatro dígitos. É também a origem da partição `ano` do lake. | ano | — |
| `nome_grande_area` | `NM_GRANDE_AREA_CONHECIMENTO` | texto | Nome da grande área de conhecimento do programa (por exemplo, Ciências da Saúde, Engenharias, Multidisciplinar). | — | — |
| `nome_area_conhecimento` | `NM_AREA_CONHECIMENTO` | texto | Nome da área de conhecimento do programa, na tabela de áreas do conhecimento da CAPES. | — | — |
| `nome_subarea_conhecimento` | `NM_SUBAREA_CONHECIMENTO` | texto | Nome da subárea de conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. | — | — |
| `nome_especialidade` | `NM_ESPECIALIDADE` | texto | Nome da especialidade do conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. | — | — |
| `codigo_area_avaliacao` | `CD_AREA_AVALIACAO` | texto | Código da área de avaliação do programa; número de 1 ou 2 dígitos, guardado como texto. | — | — |
| `nome_area_avaliacao` | `NM_AREA_AVALIACAO` | texto | Nome da área de avaliação do programa, a que a CAPES o vincula para fins de avaliação. | — | — |
| `codigo_ies` | `CD_ENTIDADE_CAPES` | texto | Código da instituição de ensino superior (IES) na CAPES, com 8 dígitos. | — | — |
| `codigo_ies_emec` | `CD_ENTIDADE_EMEC` | texto | Código da instituição no cadastro e-MEC do Ministério da Educação; número de 1 a 7 dígitos, e a fonte usa NI quando não há. | — | — |
| `sigla_ies` | `SG_ENTIDADE_ENSINO` | texto | Sigla da instituição de ensino superior do programa, como a fonte publica (pode trazer o campus, como UNESP/ARAR). | — | — |
| `nome_ies` | `NM_ENTIDADE_ENSINO` | texto | Nome da instituição de ensino superior do programa. | — | — |
| `status_juridico` | `CS_STATUS_JURIDICO` | texto | Natureza jurídica da instituição: FEDERAL, ESTADUAL, MUNICIPAL ou PARTICULAR. | — | — |
| `dependencia_administrativa` | `DS_DEPENDENCIA_ADMINISTRATIVA` | texto | Dependência administrativa da instituição: PÚBLICA ou PRIVADA. | — | — |
| `organizacao_academica` | `DS_ORGANIZACAO_ACADEMICA` | texto | Organização acadêmica da instituição (por exemplo, UNIVERSIDADE, FACULDADE, CENTRO UNIVERSITÁRIO); NÃO INFORMADO quando a fonte não a classifica. | — | — |
| `nome_regiao` | `NM_REGIAO` | texto | Nome da região do país onde fica a instituição ou o programa: NORTE, NORDESTE, SUDESTE, SUL ou CENTRO-OESTE. | — | — |
| `sigla_uf` | `SG_UF_PROGRAMA` | texto | Sigla da unidade da federação onde fica a sede do programa, com 2 letras. | — | — |
| `nome_municipio` | `NM_MUNICIPIO_PROGRAMA_IES` | texto | Nome do município sede do programa, em maiúsculas, como a fonte publica. | — | — |
| `codigo_programa` | `CD_PROGRAMA_IES` | texto | Código do programa de pós-graduação na CAPES, com 13 caracteres (os 8 primeiros são o código da instituição), como 33005010005P4. | — | — |
| `nome_programa` | `NM_PROGRAMA_IES` | texto | Nome do programa de pós-graduação, informado pela instituição e aprovado pelo Ministério da Educação. | — | — |
| `codigo_curso` | `CD_CURSO_PPG` | texto | Código do curso de pós-graduação na CAPES, com 13 ou 14 caracteres (o código do programa mais o grau), como 33004064077D3. | — | — |
| `nome_curso` | `NM_CURSO` | texto | Nome do curso de pós-graduação. | — | — |
| `nome_grau_curso` | `NM_GRAU_CURSO` | texto | Grau acadêmico do curso: MESTRADO, DOUTORADO, MESTRADO PROFISSIONAL ou DOUTORADO PROFISSIONAL. | — | — |
| `conceito_curso` | `CD_CONCEITO_CURSO` | texto | Conceito (nota) do curso na avaliação da CAPES. A fonte diz que vai de 3 a 7 para cursos recomendados, mas também traz 1, 2, A e -1; não há definição oficial de A, e o texto é mantido como veio. | — | — |
| `ano_inicio_previsto` | `AN_INICIO_PREVISTO` | inteiro | Ano previsto para o início das atividades do curso. Em curso em projeto sem ano informado a fonte grava 9999, que vira nulo aqui. | ano | — |
| `situacao_curso` | `DS_SITUACAO_CURSO` | texto | Situação do curso no ano-base: EM FUNCIONAMENTO, EM PROJETO ou EM DESATIVACAO. | — | — |
| `texto_data_situacao_curso` | `DT_SITUACAO_CURSO` | texto | Data de início da situação do curso, como texto no formato da fonte, DDMMMAAAA:HH:MM:SS (por exemplo, 18SEP2012:00:00:00). Fica como texto porque o motor de conversão ainda não lê esse formato; quando ler, a coluna vira `data_situacao_curso` (date). | — | — |
| `codigo_foto_programa_ies` | `ID_ADD_FOTO_PROGRAMA_IES` | texto | Identificador da "foto" (último envio) do programa referente à instituição; em programa em rede, a principal. | — | — |
| `codigo_foto_programa` | `ID_ADD_FOTO_PROGRAMA` | texto | Identificador da "foto" (último envio) do programa. | — | — |

## No lake

- Dataset `capes/cursos`, particionado por `ano`, um Parquet por arquivo de origem.
- O Parquet é tipado (veja a tabela Variáveis): `ano_base` e `ano_inicio_previsto` são inteiros; o resto é texto, inclusive os códigos (sem perda de zeros à esquerda), o conceito e a data da situação.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252 (todos os arquivos conferidos caíram no segundo caso).
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/cursos.columns.toml`), que também guarda o nome de cada coluna na fonte (`NM_GRAU_CURSO` vira `nome_grau_curso`, `SG_UF_PROGRAMA` vira `sigla_uf`, `CD_CURSO_PPG` vira `codigo_curso`). Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome da coluna na mensagem, até o contrato declará-la.
- Nulos: `AN_INICIO_PREVISTO` = `9999` vira nulo, por sentinela declarada no contrato (485 das 79.989 linhas dos 12 anos do lake anterior). Os 79.989 registros do lake anterior passam pelo contrato sem nenhuma falha de conversão (varredura integral, conferida em 2026-12-17).
- A partição `ano` vem da coluna do ano-base (`ano_base`) de cada linha; o ano do nome do arquivo só vale quando o arquivo não tem essa coluna, e então ele precisa ser único, senão o arquivo falha na conversão. Se o nome e a coluna divergem, vale a coluna e a conversão avisa. Se dois arquivos cobrem exatamente os mesmos anos, o de conteúdo idêntico é ignorado com aviso e o de conteúdo diferente gera erro; essa checagem vale dentro de uma única execução de conversão.
- O esquema de referência (`cursos.schema.json`) tem 28 colunas, gerado de uma conversão de ensaio de um arquivo de 2013 (cursos tem um só layout).

## Cuidados de uso

- **Arquivo `cursos_2013` obtido antes da versão 0.3.0.** A fonte não repete o mesmo arquivo em dois anos: cada um dos quatro recursos do pacote 2013 a 2016 tem o próprio ano-base. O erro estava na coleta antiga, que dava o mesmo nome aos quatro recursos; um `cursos_2013@...csv` dessa origem pode conter os dados de outro ano do pacote (por exemplo 2015). Como a partição vem de `ano_base`, o ano certo é o da coluna, não o do nome. Para ter 2013, 2014, 2015 e 2016, baixe de novo os quatro arquivos com a versão atual.
- **Reconversão de um lake antigo.** Um lake convertido a partir desses arquivos pode ter `ano=2013` com dados de outro ano e, se a conversão foi refeita por cima, linhas duplicadas; apague `capes/cursos` do lake antes de converter de novo.
- **`ano` e `ano_base`** coincidem no lake atual, porque a partição vem de `ano_base`; a divergência só existe no nome do arquivo bruto. Linha sem ano-base vai para a partição de quarentena (`ano=__HIVE_DEFAULT_PARTITION__`); um ano-base que não é número derruba a conversão do arquivo.
- **`ano_inicio_previsto` nulo.** A fonte grava `9999` (ano não informado) em cursos em projeto; o lake converte esse valor em nulo (485 linhas em 12 anos). O menor ano é 1931.
- **Conceito.** `conceito_curso` é texto: além de 3 a 7, o lake traz `1`, `2`, `-1` e `A` (1.040 linhas). Não foi achada definição oficial de `A` nem de `-1`.
- **Cursos em projeto.** `situacao_curso = EM PROJETO` (242 cursos em 2024) são cursos ainda não iniciados; exclua-os para contar cursos em funcionamento.
- **Data da situação concentrada.** Na amostra de 2024, 2.533 de 7.488 cursos têm `texto_data_situacao_curso = 18SEP2012:00:00:00` (texto no formato `DDMMMAAAA:HH:MM:SS`, com mês em inglês; converta com `str.strptime` e `%d%b%Y:%H:%M:%S`); a fonte só diz que é a data de início da situação, por isso não a use como data de criação do curso.
- **Códigos são texto.** `codigo_area_avaliacao` (`07`), `codigo_ies_emec` (pode vir `NI`) e os demais códigos e identificadores ficam como texto; não os converta para número.
- **Chave.** `codigo_curso` é único por arquivo nas amostras de 2013, 2021 e 2024.

## Exemplos

Cursos em funcionamento em 2024, por grau e região:

```python
import polars as pl

cursos = pl.scan_parquet("lake/capes/cursos/ano=2024/*.parquet")
resumo = (
    cursos.filter(
        (pl.col("ano_base") == 2024) & (pl.col("situacao_curso") == "EM FUNCIONAMENTO")
    )
    .group_by("nome_regiao", "nome_grau_curso")
    .agg(pl.len().alias("cursos"))
    .sort("nome_regiao", "nome_grau_curso")
    .collect()
)
```

## Referências

- Pacote 2021 a 2024: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-cursos-da-pos-graduacao-stricto-sensu-no-brasil
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-a-2020-cursos-da-pos-graduacao-stricto-sensu-no-brasil
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/cursos-da-pos-graduacao-stricto-sensu-do-brasil-de-2013-a-2015
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/339 (2021 a 2024), https://metadados.capes.gov.br/index.php/catalog/231 (2017 a 2020) e https://metadados.capes.gov.br/index.php/catalog/116 (2013 a 2016)
