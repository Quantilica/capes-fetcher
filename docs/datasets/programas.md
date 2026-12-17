---
dataset:
  id: programas
  fonte: capes
  titulo: Programas de pós-graduação stricto sensu
  resumo: Programas de pós-graduação stricto sensu do Brasil por ano-base, com instituição, localização, área de conhecimento e de avaliação, conceito e situação.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes de programas no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial
  cobertura: {inicio: "2013", fim: em-curso}
  unidade: um programa de pós-graduação stricto sensu em um ano-base
  granularidade: {espacial: município sede do programa (com UF e região), temporal: ano-base}
  formato_bruto: "CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho"
  lake: {estado: convertido, particoes: [ano], chave: [ano, codigo_programa], colunas: 34}
  unidades_de_medida:
    ano_base: ano
    ano_inicio_programa: ano
    ano_inicio_programa_desde_2017: ano
  dados_pessoais: nenhum
  eras:
    - {desde: "2013-01", mudanca: "Primeiro layout (32 colunas): ano de início do programa em ANO_INICIO_PROGRAMA e coluna DS_CLIENTELA_QUADRIENAL_2017 (participação na Avaliação Quadrienal 2017)"}
    - {desde: "2017-01", mudanca: "Segundo layout (32 colunas): ANO_INICIO_PROGRAMA passa a AN_INICIO_PROGRAMA, entra NM_AREA_BASICA e sai DS_CLIENTELA_QUADRIENAL_2017"}
  revisado_em: 2026-11-09
  versao_fetcher: 0.3.0
---

# Programas de pós-graduação stricto sensu

## Resumo

Cadastro anual dos programas de pós-graduação stricto sensu reconhecidos no país: instituição de ensino, município e UF sede, modalidade (acadêmico ou profissional), grau, áreas de conhecimento e de avaliação, conceito (nota), situação e se o programa é em rede. A CAPES o produz a partir da coleta na Plataforma Sucupira. Serve para contar programas por região, área, natureza da instituição e conceito, e para ligar teses e cursos aos programas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/programas` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes de programas no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | anual, com atualização em geral no primeiro semestre de cada ano, segundo o metadado oficial |
| Cobertura | 2013 a em-curso |
| Unidade (uma linha) | um programa de pós-graduação stricto sensu em um ano-base |
| Granularidade | espacial: município sede do programa (com UF e região); temporal: ano-base |
| Formato bruto | CSV por ano-base, separador ponto e vírgula, texto em Windows-1252 (nenhum arquivo conferido é UTF-8), uma linha de cabeçalho |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `codigo_programa` |
| Colunas | 34 |
| Unidades de medida | `ano_base`: ano; `ano_inicio_programa`: ano; `ano_inicio_programa_desde_2017`: ano |
| Dados pessoais | nenhum |
| Eras | 2013-01: Primeiro layout (32 colunas): ano de início do programa em ANO_INICIO_PROGRAMA e coluna DS_CLIENTELA_QUADRIENAL_2017 (participação na Avaliação Quadrienal 2017); 2017-01: Segundo layout (32 colunas): ANO_INICIO_PROGRAMA passa a AN_INICIO_PROGRAMA, entra NM_AREA_BASICA e sai DS_CLIENTELA_QUADRIENAL_2017 |
| Revisado em | 2026-11-09 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- O fetcher baixa os CSVs dos pacotes "Programas da Pós-Graduação Stricto Sensu do Brasil" do portal de dados abertos da CAPES: 2013 a 2016, 2017 a 2020 e 2021 a 2024. Cada pacote traz um CSV e um XLSX por ano-base e arquivos RDF/TTL de apoio; o fetcher usa só o CSV.
- No bruto, cada ano é `programas_<AAAA>@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`), ou, sem ela, a data do CKAN.
- Conferido em 2026-11-09 pela listagem do bruto: 12 arquivos, de 2013 a 2024, um por ano, sem lacunas.

## Conteúdo

- Unidade de análise: um programa em um ano-base. Programas em rede aparecem uma vez, sob a instituição principal; as demais ficam em `sigla_ies_rede`.
- Cobertura anunciada pela fonte: 2013 a 2024, em três pacotes. Número de programas, pelo metadado oficial: 3.568 em 2013, 3.765 em 2014, 3.946 em 2015, 4.186 em 2016, 4.709 em 2021, 4.594 em 2022, 4.659 em 2023 e 4.635 em 2024. Nos arquivos de 2013, 2021 e 2024 as linhas conferem com esses números (3.568, 4.709 e 4.635).
- Cada linha é uma "foto" do programa: a fonte explica que só a última imagem homologada de cada programa vale para a avaliação e que programas podem retificar dados depois.
- Eras: veja o cabeçalho. O arquivo de 2013 tem `ano_inicio_programa` e `clientela_quadrienal_2017`; os de 2021 e 2024 têm `ano_inicio_programa_desde_2017` e `nome_area_basica` (a coluna que a era não tem fica nula). Os arquivos de 2014 a 2016 têm o mesmo cabeçalho que o de 2013, e os de 2017 a 2024 o mesmo que o de 2021 (cabeçalhos conferidos na listagem do bruto).

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/programas.columns.toml`): nome no lake, nome na fonte (os de todas as eras, quando mudam), tipo, descrição e unidade. As descrições seguem os metadados oficiais da CAPES; onde a fonte não define a variável, a célula diz "não informado pela fonte". Colunas de data e hora ficam como texto (prefixo `texto_`), porque os formatos da fonte (`DDMMMAAAA:HH:MM:SS` e `DD/MM/AAAA HH:MM:SS`) ainda não têm leitor no motor de conversão. A coluna "Período" fica vazia: o esquema de referência vem de um lake de ensaio, que não representa os anos de cada layout; os anos em que cada coluna existe estão na descrição. Os layouts são P1 (2013 a 2016) e P2 (2017 em diante).

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano_base` | `AN_BASE` | inteiro | Ano-base das atividades declaradas pelo programa à CAPES, com quatro dígitos. É também a origem da partição `ano` do lake. | ano | — |
| `nome_grande_area` | `NM_GRANDE_AREA_CONHECIMENTO` | texto | Nome da grande área de conhecimento do programa (por exemplo, Ciências da Saúde, Engenharias, Multidisciplinar). | — | — |
| `nome_area_conhecimento` | `NM_AREA_CONHECIMENTO` | texto | Nome da área de conhecimento do programa, na tabela de áreas do conhecimento da CAPES. | — | — |
| `nome_area_basica` | `NM_AREA_BASICA` | texto | Nome da área básica do conhecimento do programa, nível da tabela de áreas entre a área e a subárea. Só existe a partir do arquivo de 2017; antes fica nulo. | — | — |
| `nome_subarea_conhecimento` | `NM_SUBAREA_CONHECIMENTO` | texto | Nome da subárea de conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. | — | — |
| `nome_especialidade` | `NM_ESPECIALIDADE` | texto | Nome da especialidade do conhecimento do programa; a fonte usa NÃO SE APLICA quando não há. | — | — |
| `codigo_area_avaliacao` | `CD_AREA_AVALIACAO` | texto | Código da área de avaliação do programa; número de 1 ou 2 dígitos, guardado como texto. | — | — |
| `nome_area_avaliacao` | `NM_AREA_AVALIACAO` | texto | Nome da área de avaliação do programa, a que a CAPES o vincula para fins de avaliação. | — | — |
| `codigo_ies` | `CD_ENTIDADE_CAPES` | texto | Código da instituição de ensino superior (IES) na CAPES, com 8 dígitos. | — | — |
| `codigo_ies_emec` | `CD_ENTIDADE_EMEC` | texto | Código da instituição no cadastro e-MEC do Ministério da Educação; número de 1 a 7 dígitos, e a fonte usa NI quando não há. | — | — |
| `sigla_ies` | `SG_ENTIDADE_ENSINO` | texto | Sigla da instituição de ensino superior do programa, como a fonte publica (pode trazer o campus, como UNESP/ARAR). | — | — |
| `nome_ies` | `NM_ENTIDADE_ENSINO` | texto | Nome da instituição de ensino superior do programa. | — | — |
| `em_rede` | `IN_REDE` | lógico | Verdadeiro quando o programa é oferecido em rede, com mais de uma instituição (SIM na fonte); falso quando não é (NÃO). | — | — |
| `sigla_ies_rede` | `SG_ENTIDADE_ENSINO_REDE` | texto | Siglas das instituições que formam a rede do programa, separadas por ponto e vírgula quando são várias; nas linhas fora de rede repete a sigla da própria instituição. | — | — |
| `status_juridico` | `CS_STATUS_JURIDICO` | texto | Natureza jurídica da instituição: FEDERAL, ESTADUAL, MUNICIPAL ou PARTICULAR. | — | — |
| `dependencia_administrativa` | `DS_DEPENDENCIA_ADMINISTRATIVA` | texto | Dependência administrativa da instituição: PÚBLICA ou PRIVADA. | — | — |
| `organizacao_academica` | `DS_ORGANIZACAO_ACADEMICA` | texto | Organização acadêmica da instituição (por exemplo, UNIVERSIDADE, FACULDADE, CENTRO UNIVERSITÁRIO); NÃO INFORMADO quando a fonte não a classifica. | — | — |
| `nome_regiao` | `NM_REGIAO` | texto | Nome da região do país onde fica a instituição ou o programa: NORTE, NORDESTE, SUDESTE, SUL ou CENTRO-OESTE. | — | — |
| `sigla_uf` | `SG_UF_PROGRAMA` | texto | Sigla da unidade da federação onde fica a sede do programa, com 2 letras. | — | — |
| `nome_municipio` | `NM_MUNICIPIO_PROGRAMA_IES` | texto | Nome do município sede do programa, em maiúsculas, como a fonte publica. | — | — |
| `nome_modalidade_programa` | `NM_MODALIDADE_PROGRAMA` | texto | Modalidade do programa: ACADÊMICO ou PROFISSIONAL. | — | — |
| `codigo_programa` | `CD_PROGRAMA_IES` | texto | Código do programa de pós-graduação na CAPES, com 13 caracteres (os 8 primeiros são o código da instituição), como 33005010005P4. | — | — |
| `nome_programa` | `NM_PROGRAMA_IES` | texto | Nome do programa de pós-graduação, informado pela instituição e aprovado pelo Ministério da Educação. | — | — |
| `nome_programa_idioma` | `NM_PROGRAMA_IDIOMA` | texto | Nome do programa em outro idioma, em geral o inglês, informado pela instituição. | — | — |
| `nome_grau_programa` | `NM_GRAU_PROGRAMA` | texto | Graus que o programa oferece, como a fonte publica (por exemplo, MESTRADO, MESTRADO/DOUTORADO, MESTRADO PROFISSIONAL). | — | — |
| `conceito_programa` | `CD_CONCEITO_PROGRAMA` | texto | Conceito (nota) do programa na avaliação da CAPES. A fonte diz que vai de 3 a 7 para programas recomendados, mas também traz 1, 2 e A; não há definição oficial de A, e o texto é mantido como veio. | — | — |
| `ano_inicio_programa` | `ANO_INICIO_PROGRAMA` | inteiro | Ano de início do programa, como a fonte o publicava nos arquivos de 2013 a 2016 (coluna ANO_INICIO_PROGRAMA); de 2017 em diante o mesmo dado está em `ano_inicio_programa_desde_2017`. | ano | — |
| `ano_inicio_programa_desde_2017` | `AN_INICIO_PROGRAMA` | inteiro | Ano de início do programa, como a fonte o publica nos arquivos de 2017 em diante (coluna AN_INICIO_PROGRAMA); nos de 2013 a 2016 o dado está em `ano_inicio_programa`. | ano | — |
| `anos_inicio_cursos` | `AN_INICIO_CURSO` | texto | Ano de início do curso do programa, como texto: um ano (1988) ou o par dos anos de início do mestrado e do doutorado separados por barra (1988/1993). Fica como texto por causa do par. | — | — |
| `situacao_programa` | `DS_SITUACAO_PROGRAMA` | texto | Situação do programa no ano-base: EM FUNCIONAMENTO ou EM DESATIVACAO. | — | — |
| `texto_data_situacao_programa` | `DT_SITUACAO_PROGRAMA` | texto | Data de início da situação do programa, como texto no formato da fonte, DDMMMAAAA:HH:MM:SS (por exemplo, 01NOV2011:00:00:00). Fica como texto porque o motor de conversão ainda não lê esse formato; quando ler, a coluna vira `data_situacao_programa` (date). | — | — |
| `codigo_foto_programa_ies` | `ID_ADD_FOTO_PROGRAMA_IES` | texto | Identificador da "foto" (último envio) do programa referente à instituição; em programa em rede, a principal. | — | — |
| `codigo_foto_programa` | `ID_ADD_FOTO_PROGRAMA` | texto | Identificador da "foto" (último envio) do programa. | — | — |
| `clientela_quadrienal_2017` | `DS_CLIENTELA_QUADRIENAL_2017` | texto | Clientela do programa na avaliação quadrienal de 2017, como a fonte publica (por exemplo, AVALIAÇÃO, ACOMPANHAMENTO, NÃO). Só existe nos arquivos de 2013 a 2016; depois fica nulo. | — | — |

## No lake

- Dataset `capes/programas`, particionado por `ano`, um Parquet por arquivo de origem.
- O Parquet é tipado (veja a tabela Variáveis): `ano_base` e os dois anos de início do programa são inteiros, `em_rede` é lógico (`SIM`/`NÃO` na fonte); o resto é texto, inclusive os códigos (sem perda de zeros à esquerda), o conceito e a data da situação.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252 (todos os arquivos conferidos caíram no segundo caso).
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/programas.columns.toml`), que também guarda o nome de cada coluna na fonte (`NM_MODALIDADE_PROGRAMA` vira `nome_modalidade_programa`, `SG_UF_PROGRAMA` vira `sigla_uf`, `IN_REDE` vira o lógico `em_rede`). Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome da coluna na mensagem, até o contrato declará-la.
- A coluna do ano de início do programa tem um nome em cada era e continua com dois nomes no lake: `ano_inicio_programa` (de `ANO_INICIO_PROGRAMA`, 2013 a 2016) e `ano_inicio_programa_desde_2017` (de `AN_INICIO_PROGRAMA`). Cada uma fica nula nos anos da outra.
- Os 51.901 registros do lake anterior passam pelo contrato sem nenhuma falha de conversão (varredura integral, conferida em 2026-12-17).
- A partição `ano` vem da coluna do ano-base (`ano_base`) de cada linha; o ano do nome do arquivo só vale quando o arquivo não tem essa coluna, e então ele precisa ser único, senão o arquivo falha na conversão. Se o nome e a coluna divergem, vale a coluna e a conversão avisa. Se dois arquivos cobrem exatamente os mesmos anos, o de conteúdo idêntico é ignorado com aviso e o de conteúdo diferente gera erro; essa checagem vale dentro de uma única execução de conversão.
- O esquema de referência (`programas.schema.json`) tem 34 colunas, gerado de uma conversão de ensaio de um arquivo de cada layout (2013 e 2017).

## Cuidados de uso

- **A coluna do ano de início muda de nome.** Para uma série de 2013 a 2024, use `pl.coalesce("ano_inicio_programa", "ano_inicio_programa_desde_2017")` (as duas são inteiras). Evidência: esquemas de 2013 e 2021 (2026-11-09, versão 0.3.0).
- **Um programa aparece em todos os anos em que existiu.** Para contar programas, filtre por um ano; somar linhas de vários anos conta o mesmo programa várias vezes.
- **Programas em rede.** O programa conta sob a instituição principal; `sigla_ies_rede` lista as demais (separadas por `;` quando são várias). Em 2024, 157 dos 4.635 programas são em rede (`em_rede = true`).
- **Conceito.** `conceito_programa` é texto: a fonte diz que a nota varia de 3 a 7, mas o lake traz também `1`, `2` e `A` (995 linhas). Não foi achada definição oficial de `A`.
- **Data em texto no formato `28AUG2019:00:00:00`.** `texto_data_situacao_programa` fica como texto. Converta com `str.strptime` usando o formato `%d%b%Y:%H:%M:%S` e meses em inglês.
- **`anos_inicio_cursos` é texto.** Traz um ano (`1988`) ou o par dos anos de início do mestrado e do doutorado (`1988/1993`).
- **`codigo_ies_emec` pode vir `NI`.** Não use como número.
- **Chave.** `codigo_programa` é único por ano nas amostras de 2013, 2021 e 2024 (3.568, 4.709 e 4.635 linhas, uma por código).
- **Retificações.** A fonte avisa que os programas podem retificar informações depois do envio, e o pacote 2017 a 2020 declara que os dados de 2017 a 2019 foram substituídos com a reabertura do calendário de envio; a versão coletada de cada ano pode mudar.

## Exemplos

Programas por região e modalidade no ano de 2024:

```python
import polars as pl

programas = pl.scan_parquet("lake/capes/programas/ano=2024/*.parquet")
resumo = (
    programas.group_by("nome_regiao", "nome_modalidade_programa")
    .agg(pl.len().alias("programas"))
    .sort("nome_regiao", "nome_modalidade_programa")
    .collect()
)
```

Evolução do número de programas por ano, lendo cada ano separadamente (cada era tem colunas que a outra não tem):

```python
from pathlib import Path

evolucao = pl.DataFrame(
    {
        "ano": [int(d.name[4:]) for d in sorted(Path("lake/capes/programas").glob("ano=[0-9]*"))],
        "programas": [
            pl.scan_parquet(d / "*.parquet").select(pl.col("codigo_programa").n_unique()).collect().item()
            for d in sorted(Path("lake/capes/programas").glob("ano=[0-9]*"))
        ],
    }
)
```

## Referências

- Pacote 2021 a 2024: https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-a-2020-programas-da-pos-graduacao-stricto-sensu-no-brasil
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/programas-da-pos-graduacao-stricto-census-do-brasil-de-2013-a-2015
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/345 (2021 a 2024), https://metadados.capes.gov.br/index.php/catalog/230 (2017 a 2020) e https://metadados.capes.gov.br/index.php/catalog/117 (2013 a 2016)
