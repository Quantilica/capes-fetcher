---
dataset:
  id: contratos
  fonte: capes
  titulo: Contratos realizados pela CAPES
  resumo: Contratos administrativos (e, de 2013 a 2016, termos aditivos) firmados pela CAPES com empresas e fornecedores, com a empresa, o número do contrato, a vigência e o valor máximo, de 2010 a 2025.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Coordenação-Geral de Recursos Logísticos (CGLOG)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-contratos-realizados-pela-capes
  licenca: "Creative Commons Attribution (CC BY), conforme os pacotes de contratos no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: por período, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência
  cobertura: {inicio: "2010", fim: em-curso}
  unidade: um contrato (ou, de 2013 a 2016, um termo aditivo) da CAPES com uma empresa
  granularidade: {espacial: nenhuma (órgão único), temporal: ano de registro do contrato}
  formato_bruto: "CSV por período (uma edição por pacote do portal), separador ponto e vírgula, texto em Windows-1252 até 2023 e UTF-8 na edição de 2025; uma linha de cabeçalho; oito colunas (nove em 2021 e 2022)"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 9}
  unidades_de_medida:
    ano_contrato: ano
    valor_contrato: "R$ (USD nos contratos de moeda USD, 2021 e 2022)"
  dados_pessoais:
    - {coluna: nome_empresa, categoria: "nome da empresa contratada; pode ser nome de pessoa física (empresário individual)"}
    - {coluna: cnpj_empresa, categoria: "CNPJ da contratada; o de empresário individual está ligado a uma pessoa física"}
  eras:
    - {desde: "2013-01", mudanca: "Edição 2013 a 2016 (8 colunas): cada linha é um contrato ou um termo aditivo (TP_CONTRATO); início da vigência em DDMMMAAAA em inglês (01JAN2013), fim em DD/MM/AAAA; valor no formato $1,234.56"}
    - {desde: "2017-01", mudanca: "Edição 2017 a 2020 (8 colunas): TP_CONTRATO passa a ser a categoria do objeto (Serviços, TIC, Compras, Mão de obra exclusiva); datas de vigência em D/M/AAAA e M/D/AAAA misturados, sem zero à esquerda; valor em $1,234.56"}
    - {desde: "2021-01", mudanca: "Edição 2021 a 2022 (9 colunas): acrescenta CD_MOEDA (BRL ou USD); o valor vem como número simples; contratos do Portal de Periódicos em USD, com o texto Instituição estrangeira no lugar do CNPJ"}
    - {desde: "2023-01", mudanca: "Edição 2023 a 2024 (8 colunas, sem moeda): início e fim da vigência só com o ano (AAAA); fornecedor estrangeiro com código EX seguido de sete caracteres (quase sempre dígitos) no lugar do CNPJ; valor sempre em reais; nome da empresa cortado em parte das linhas; TP_CONTRATO vira Administrativo (e Admnistrativo)"}
    - {desde: "2025-01", mudanca: "Edição 2025 a 2026 (8 colunas), em UTF-8: valor no formato R$ 1.234,56 e R$ 1,234.56 misturados; o fim da vigência pode ser o texto Indeterminado"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# Contratos realizados pela CAPES

## Resumo

Lista dos contratos administrativos que a CAPES firmou com empresas para fornecer produtos e prestar serviços: tecnologia da informação, mão de obra terceirizada, compras e, em valor, as assinaturas de bases de periódicos do Portal de Periódicos (fornecedores estrangeiros). Cada linha traz a empresa, o número do contrato, a vigência e o valor máximo do contrato. A CAPES a produz a partir do sistema de contratos do governo federal (SIASG, pelo software Consiafi) e a publica por período, sem frequência fixa. Serve para conhecer quem fornece à CAPES e quanto o órgão se compromete a pagar.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/contratos` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Coordenação-Geral de Recursos Logísticos (CGLOG) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2023-a-2025-contratos-realizados-pela-capes |
| Licença | Creative Commons Attribution (CC BY), conforme os pacotes de contratos no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | por período, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência |
| Cobertura | 2010 a em-curso |
| Unidade (uma linha) | um contrato (ou, de 2013 a 2016, um termo aditivo) da CAPES com uma empresa |
| Granularidade | espacial: nenhuma (órgão único); temporal: ano de registro do contrato |
| Formato bruto | CSV por período (uma edição por pacote do portal), separador ponto e vírgula, texto em Windows-1252 até 2023 e UTF-8 na edição de 2025; uma linha de cabeçalho; oito colunas (nove em 2021 e 2022) |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `ano_contrato`: ano; `valor_contrato`: R$ (USD nos contratos de moeda USD, 2021 e 2022) |
| Dados pessoais | `nome_empresa` (nome da empresa contratada; pode ser nome de pessoa física (empresário individual)); `cnpj_empresa` (CNPJ da contratada; o de empresário individual está ligado a uma pessoa física) |
| Eras | 2013-01: Edição 2013 a 2016 (8 colunas): cada linha é um contrato ou um termo aditivo (TP_CONTRATO); início da vigência em DDMMMAAAA em inglês (01JAN2013), fim em DD/MM/AAAA; valor no formato $1,234.56; 2017-01: Edição 2017 a 2020 (8 colunas): TP_CONTRATO passa a ser a categoria do objeto (Serviços, TIC, Compras, Mão de obra exclusiva); datas de vigência em D/M/AAAA e M/D/AAAA misturados, sem zero à esquerda; valor em $1,234.56; 2021-01: Edição 2021 a 2022 (9 colunas): acrescenta CD_MOEDA (BRL ou USD); o valor vem como número simples; contratos do Portal de Periódicos em USD, com o texto Instituição estrangeira no lugar do CNPJ; 2023-01: Edição 2023 a 2024 (8 colunas, sem moeda): início e fim da vigência só com o ano (AAAA); fornecedor estrangeiro com código EX seguido de sete caracteres (quase sempre dígitos) no lugar do CNPJ; valor sempre em reais; nome da empresa cortado em parte das linhas; TP_CONTRATO vira Administrativo (e Admnistrativo); 2025-01: Edição 2025 a 2026 (8 colunas), em UTF-8: valor no formato R$ 1.234,56 e R$ 1,234.56 misturados; o fim da vigência pode ser o texto Indeterminado |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- O fetcher baixa os CSVs dos pacotes "Contratos realizados pela CAPES" do portal de dados abertos, **descobertos pelo tema** no CKAN (grupo `contratos-realizados-pela-capes`): 2013 a 2016, 2017 a 2020, 2021 a 2022 e 2023 a 2025. O pacote 2023 a 2025 traz dois CSVs (2023 e 2024; 2025 e 2026); os outros trazem um. Uma edição nova entra na coleta sem mudança no fetcher.
- No bruto, cada arquivo é `contratos_<AAAA>@<AAAAMMDD>.csv`: `AAAA` é o primeiro ano do período do recurso (2013, 2017, 2021, 2023 e 2025) e o sufixo é a data da última modificação do arquivo na fonte.
- Cada pacote traz também o PDF de metadados; ele não é baixado.
- Um arquivo traz contratos de mais de um ano de registro (a edição 2013 a 2016 tem 2010 a 2016): no lake a partição é o ano do contrato, não o do arquivo.

## Conteúdo

- Unidade de análise: um contrato, identificado por `numero_contrato` (NN/AAAA) e `ano_contrato`. Na edição de 2013 a 2016 a linha pode ser também um termo aditivo (151 das 297 linhas), que repete o número do contrato original: 170 números distintos em 297 linhas.
- Cobertura real: 2010 a 2025, 5 arquivos, 558 linhas: 297 (2013 a 2016), 58 (2017 a 2020), 54 (2021 e 2022), 105 (2023 e 2024) e 44 (2025). Contratos por ano de registro: 6 (2010), 4 (2011), 46 (2012), 62 (2013), 63 (2014), 53 (2015), 63 (2016), 12 (2017), 18 (2018), 13 (2019), 16 (2020), 20 (2021), 33 (2022), 32 (2023), 73 (2024) e 44 (2025).
- O metadado oficial das edições de 2023 em diante diz 54 casos, e os arquivos trazem 105 e 44 linhas; o de 2017 a 2020 diz 58 e confere. As descrições do metadado também ficaram para trás em outros pontos (veja os cuidados de uso).
- Layouts: oito colunas em todas as edições, nove (com a moeda) em 2021 e 2022; o que muda é a forma dos valores (veja as eras no cabeçalho).

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/contratos.columns.toml`): nome no lake, nome na fonte, tipo, descrição e unidade. As descrições seguem a lista de variáveis do metadado oficial; o que vai além dele está marcado como deduzido. A coluna "Período" vem do esquema de referência, gerado de uma conversão de teste dos 5 arquivos, e mostra os anos de registro em que cada coluna existe.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano_contrato` | `AN_CONTRATO` | inteiro | Ano de registro do contrato ou do termo aditivo no sistema de contratos do governo federal (SIASG), que indica o ano de início da vigência do instrumento, segundo o metadado oficial. É também a origem da partição `ano` do lake. | ano | 2010 a 2025 |
| `numero_contrato` | `NR_CONTRATO` | texto | Número do contrato na CAPES, no formato NN/AAAA ou NNNNN/AAAA. Segundo o metadado oficial, é sequencial dentro de um ano e único para cada contrato; o mesmo número se repete nas linhas de termo aditivo (2013 a 2016). | — | 2010 a 2025 |
| `cnpj_empresa` | `NR_CNPJ` | texto | CNPJ da empresa contratada, no formato 99.999.999/9999-99. Não é só CNPJ: para fornecedor estrangeiro a fonte grava o texto Instituição estrangeira (2021 e 2022) ou um código EX seguido de sete caracteres (quase sempre dígitos), como EX9999999 (2023 em diante; padrão deduzido, sem definição na fonte); há CNPJ truncado (00.000.00) e com espaço no meio. Mantido como veio. | — | 2010 a 2025 |
| `nome_empresa` | `NM_EMPRESA` | texto | Nome da empresa com a qual o contrato foi firmado. De 2023 em diante muitos nomes vêm cortados (29 caracteres em 29 das 105 linhas do arquivo de 2023 e em 21 das 44 de 2025). O metadado oficial diz que são sempre empresas brasileiras, mas os arquivos trazem também editoras e bases estrangeiras (Portal de Periódicos) e empresários individuais com nome de pessoa (de 2023 em diante). | — | 2010 a 2025 |
| `inicio_vigencia` | `AN_INICIO_VIGENCIA` | texto | Início da vigência do contrato, em texto, como a fonte publica. O nome da coluna diz ano (AN_), mas o conteúdo muda por edição: data DDMMMAAAA em inglês (01JAN2013) em 2013 a 2016; data com dia e mês em ordem que varia de linha para linha (D/M/AAAA e M/D/AAAA, com e sem zero à esquerda, às vezes com espaço antes) em 2017 a 2022; só o ano (AAAA) de 2023 em diante. Não é convertido para data porque o dia e o mês não se distinguem com segurança (veja a página do dataset). | — | 2010 a 2025 |
| `fim_vigencia` | `AN_FIM_VIGENCIA` | texto | Fim da vigência do contrato, em texto, como a fonte publica, nas mesmas formas de `inicio_vigencia` (data DD/MM/AAAA em 2013 a 2016, com dois valores vazios; D/M ou M/D em 2017 a 2022; AAAA em 2023 e 2024) e, em 2025 e 2026, também um texto livre (Indeterminado) quando não há data de fim. | — | 2010 a 2025 |
| `moeda` | `CD_MOEDA` | texto | Código da moeda do contrato (BRL ou USD). Só existe na edição de 2021 e 2022; nas demais, o valor é em reais, segundo o metadado oficial de 2017 a 2020 e de 2023 em diante. | — | 2020 a 2022 |
| `valor_contrato` | `VL_CONTRATO` | decimal | Valor máximo do contrato, estimativa do máximo que pode ser gasto: não é o valor efetivamente pago. Em reais, exceto onde `moeda` diz USD (2021 e 2022). A forma do número muda por edição ($1,234.56 em 2013 a 2020; 1234.56 em 2021 a 2024; R$ 1.234,56 e R$ 1,234.56 misturados em 2025 e 2026); o conversor lê todas por seu formato. Em termo aditivo (2013 a 2016) é o valor do termo. | R$ (ou a moeda de `moeda`) | 2010 a 2025 |
| `tipo_contrato` | `TP_CONTRATO` | texto | Tipo do contrato, com significado que muda por edição: CONTRATO ou TERMO ADITIVO (2013 a 2016, como diz o metadado oficial); categoria do objeto (Serviços, TIC, Compras, Mão de obra exclusiva, Portal de Periódicos da CAPES...) em 2017 a 2022; Administrativo (com a grafia Admnistrativo em parte das linhas) de 2023 em diante. O metadado oficial de 2017 a 2020 ainda descreve a versão antiga (contrato ou termo aditivo). | — | 2010 a 2025 |

## No lake

- Dataset `capes/contratos`, particionado por `ano` (o ano de registro do contrato, `ano_contrato`), um Parquet por arquivo de origem e ano.
- O Parquet é tipado: `ano_contrato` é inteiro e `valor_contrato` é decimal com duas casas (`decimal(18,2)`); o resto é texto, inclusive as datas de vigência.
- **As datas de vigência ficam como texto.** `AN_INICIO_VIGENCIA` e `AN_FIM_VIGENCIA` trazem uma data DDMMMAAAA (2013 a 2016), uma data com dia e mês em ordem que muda de linha para linha (2017 a 2022), só o ano (2023 em diante) ou um texto livre. Em 2017 a 2020 as duas ordens têm a mesma forma: `03/10/2018` pode ser 3 de outubro ou 10 de março, e há linhas das duas ordens no mesmo arquivo (as de dia maior que 12 mostram que as duas existem). A conversão não adivinha: guarda o texto, sem o espaço que a fonte põe antes de parte das linhas. O ano (quatro dígitos) é seguro em todas as formas.
- O valor lê as quatro formas pela forma do número (`$1,234.56`, `1234.56`, `R$ 1.234,56`, `R$ 1,234.56`); o prefixo `$` ou `R$` sai. Um valor ambíguo (`R$ 1.234` sem casas) derruba o arquivo, com o valor na mensagem, em vez de ser lido como 1,234.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252.
- **Leia o lake com união por nome de coluna.** A coluna `moeda` só existe nos arquivos de 2021 e 2022; nas outras edições o Parquet não a traz. Ao ler várias partições juntas, use a união por nome (em polars, `missing_columns="insert"` e `extra_columns="ignore"`, como no exemplo abaixo), senão a leitura falha na primeira partição que não tem a coluna.
- A partição `ano` vem de `AN_CONTRATO`; linha sem ano vai para a partição de quarentena. Dois arquivos que cobrem exatamente os mesmos anos geram erro, se o conteúdo difere.
- O nome e o CNPJ da empresa são gravados como a fonte os publica.
- O esquema de referência (`contratos.schema.json`) tem 9 colunas, gerado de uma conversão de teste dos 5 arquivos.
- `valor_contrato` não tolera valor que não seja número em nenhuma das quatro formas: uma linha inválida derruba a conversão do arquivo, com o valor na mensagem, em vez de virar nulo. O valor vazio continua nulo.

## Cuidados de uso

- **Valor máximo, não valor pago.** `valor_contrato` é, segundo o metadado oficial, o valor máximo do contrato, quase sempre uma estimativa do teto, e não reflete o que foi pago. Somar valores de arquivos diferentes pode contar duas vezes o mesmo contrato (a edição de 2013 a 2016 repete o contrato em cada termo aditivo).
- **Moeda.** Em 2021 e 2022 `moeda` diz BRL ou USD (19 de 54 linhas em USD, as do Portal de Periódicos); nas outras edições o metadado oficial diz que o valor é em reais, inclusive para os fornecedores estrangeiros de 2023 em diante (valores de até R$ 411 milhões). Não some `valor_contrato` de 2021 e 2022 sem separar por `moeda`. Nas edições anteriores a 2021 a fonte escreve `$` antes do valor; o metadado oficial de 2017 a 2020 diz "em reais", e o `$` é lido como reais (deduzido).
- **`tipo_contrato` muda de sentido.** Em 2013 a 2016 vale CONTRATO ou TERMO ADITIVO (como diz o metadado oficial); em 2017 a 2022 é a categoria do objeto; de 2023 em diante é Administrativo (e a grafia errada Admnistrativo, em 66 das 149 linhas de 2023 a 2025). O metadado oficial de 2017 a 2020 ainda descreve o sentido antigo.
- **Nem toda `cnpj_empresa` é CNPJ.** Há o texto Instituição estrangeira (19 linhas de 2021 e 2022), códigos de fornecedor estrangeiro (`EX` e sete caracteres, quase sempre dígitos; 62 linhas de 2023 em diante; padrão deduzido), que em 2025 incluem letras (`EX00EBSCO`, `EXTAYLOR1`), e, em 2013 a 2016, 6 linhas com um número e uma barra que não é CNPJ (`115406/20415`, 5 vezes, e `154040/15257`), um CNPJ cortado (`00.000.00`) e um com espaço no meio. Para identificar a empresa, use o CNPJ só nas linhas em que ele tem o formato 99.999.999/9999-99.
- **Nem toda empresa é brasileira nem é empresa.** O metadado oficial diz que os contratos são sempre com empresas brasileiras; os arquivos trazem editoras e bases científicas estrangeiras e, em 2023 e 2024, empresários individuais com nome de pessoa.
- **Nomes cortados.** De 2023 em diante parte dos nomes de empresa vem cortada (21 das 44 linhas de 2025 têm 29 caracteres).
- **Valor de 1 centavo** (um contrato de 2019 em 2017 a 2020): é o valor publicado.
- **Fim da vigência vazio** em 2 linhas de 2014 (contratos do tipo CONTRATO) e `Indeterminado` em 2 linhas de 2025.

## Exemplos

Contratos por ano de registro e valor máximo somado, só em reais (exclui os contratos em dólar de 2021 e 2022):

```python
import polars as pl

contratos = (
    pl.scan_parquet(
        "lake/capes/contratos/ano=*/*.parquet",
        hive_partitioning=True,
        missing_columns="insert",
        extra_columns="ignore",
    )
    .filter(pl.col("moeda").is_null() | (pl.col("moeda") == "BRL"))
    .group_by("ano")
    .agg(
        pl.len().alias("linhas"),
        pl.col("valor_contrato").sum().alias("valor_maximo_reais"),
    )
    .sort("ano")
    .collect()
)
```

## Referências

- Pacote 2023 a 2025: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-contratos-realizados-pela-capes
- Pacote 2021 a 2022: https://dadosabertos.capes.gov.br/dataset/2021-a-2022-contratos-realizados-pela-capes
- Pacote 2017 a 2020: https://dadosabertos.capes.gov.br/dataset/2017-a-2020-contratos-realizados-pela-capes
- Pacote 2013 a 2016: https://dadosabertos.capes.gov.br/dataset/dados-relacionados-a-contratos-realizados-pela-capes-2013-a-2016
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/323 (2023 a 2025), https://metadados.capes.gov.br/index.php/catalog/268 (2021 a 2022), https://metadados.capes.gov.br/index.php/catalog/215 (2017 a 2020) e https://metadados.capes.gov.br/index.php/catalog/120 (2013 a 2016)
