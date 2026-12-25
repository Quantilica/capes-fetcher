---
dataset:
  id: bolsistas-proeb
  fonte: capes
  titulo: Bolsistas do ProEB (mestrados profissionais em rede nacional)
  resumo: Pagamentos mensais de bolsas aos bolsistas dos mestrados profissionais em rede nacional do ProEB (PROFMAT, PROFLETRAS, PROFHISTORIA e outros), por instituição, programa e mês de referência, do ano-base 2025.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab
  licenca: "Creative Commons Attribution (CC BY), conforme o pacote em que o arquivo é publicado no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: sem periodicidade própria; um único arquivo (ano-base 2025), publicado dentro do pacote de bolsistas da UAB
  cobertura: {inicio: "2025", fim: "2025"}
  unidade: o pagamento de bolsa de um bolsista do ProEB em um mês de referência
  granularidade: {espacial: "instituição de ensino superior", temporal: mês de referência do pagamento}
  formato_bruto: "CSV único (ano-base 2025), separador ponto e vírgula, texto em Windows-1252, uma linha de cabeçalho, 13 colunas"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 12}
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
    - {desde: "2025-01", mudanca: "Único layout conferido (13 colunas): sigla do programa, instituição, bolsista, CPF mascarado, nível, mês de referência, início e fim da vinculação e valor. Os arquivos do ProEB de 2013 a 2022, do tema próprio do ProEB no portal, têm outro layout (sem CPF e sem valor, com sigla do nível e UF) e não são coletados"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.6.4
---

# Bolsistas do ProEB (mestrados profissionais em rede nacional)

## Resumo

Registro dos pagamentos de bolsas do ProEB, o conjunto de mestrados profissionais em rede nacional para professores da educação básica (PROFMAT, PROFLETRAS, PROFHISTORIA, PROFBIO e outros), pagas pela CAPES no ano de 2025. Cada linha é o pagamento a um bolsista em um mês, com a instituição de ensino superior, o programa e o valor em reais. Serve para medir o volume de bolsas pagas por programa, instituição e mês em 2025.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/bolsistas-proeb` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab |
| Licença | Creative Commons Attribution (CC BY), conforme o pacote em que o arquivo é publicado no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | sem periodicidade própria; um único arquivo (ano-base 2025), publicado dentro do pacote de bolsistas da UAB |
| Cobertura | 2025 a 2025 |
| Unidade (uma linha) | o pagamento de bolsa de um bolsista do ProEB em um mês de referência |
| Granularidade | espacial: instituição de ensino superior; temporal: mês de referência do pagamento |
| Formato bruto | CSV único (ano-base 2025), separador ponto e vírgula, texto em Windows-1252, uma linha de cabeçalho, 13 colunas |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 12 |
| Unidades de medida | `ano`: ano; `mes`: mês (1 a 12); `ano_inicio_bolsa`: ano; `mes_inicio_bolsa`: mês (1 a 12); `ano_fim_bolsa`: ano; `mes_fim_bolsa`: mês (1 a 12); `valor_pagamento`: R$ |
| Dados pessoais | `nome_bolsista` (nome); `cpf_bolsista` (CPF do bolsista, parcialmente mascarado pela fonte (***.999.999-**)) |
| Eras | 2025-01: Único layout conferido (13 colunas): sigla do programa, instituição, bolsista, CPF mascarado, nível, mês de referência, início e fim da vinculação e valor. Os arquivos do ProEB de 2013 a 2022, do tema próprio do ProEB no portal, têm outro layout (sem CPF e sem valor, com sigla do nível e UF) e não são coletados |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.6.4 |

## Origem e coleta

- **É um ano único, publicado fora do lugar.** A CAPES tem um tema próprio para o ProEB no portal ("Bolsas dos Mestrados Profissionais em Rede Nacional (ProEB)"), com pacotes de 2013 a 2022. O ano-base 2025 não está nele: a fonte o publica **dentro do pacote de bolsistas da Universidade Aberta do Brasil (UAB) 2023 a 2025**, como o terceiro CSV (`br-capes-bolsas-proeb-2025-2026-10-01.csv`, 38.580 linhas). O nome do arquivo, as colunas (siglas PROFMAT, PROFLETRAS, PROFHISTORIA e outras; nível MESTRADO PROFISSIONAL) e os valores o identificam como do ProEB, e o `bolsistas-uab` o deixa de fora por isso (conferido em 2026-12-25).
- O catálogo do fetcher aponta para esse arquivo explicitamente: o pacote `2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab` e o trecho `proeb` no nome do arquivo. Os pacotes do tema do ProEB continuam catalogados como listados, sem download. O pacote 2023 a 2025 do tema do ProEB deixou de ser público em 2026-11-28 e não voltou até 2026-12-25; **não há dado do ProEB de 2023 e 2024 na fonte**.
- No bruto, o arquivo é `bolsistas-proeb_2025@<AAAAMMDD>.csv`, em que o sufixo é a data da última modificação do arquivo na fonte (`Last-Modified`); o ano do nome é o primeiro ano do recurso (2025).
- **Se a fonte mover, renomear ou corrigir o arquivo**, a listagem de `bolsistas-proeb` falha com a causa (o pacote já não traz um CSV com `proeb` no nome), em vez de seguir com uma coleta vazia; o `sync` registra o erro `descoberta:bolsistas-proeb`, segue com os outros grupos e sai com o código 3 de coleta parcial; o comando `discover` acusa a origem ausente (`ORIGEM AUSENTE bolsistas-proeb`, ou `missing_origins` na saída JSON) e, se o arquivo foi para um pacote novo do tema do ProEB, também esse pacote como novo. Nesse caso é preciso mudar a origem no catálogo (`catalog_bolsistas_proeb.py`). Se a CAPES corrigir o pacote tirando o arquivo do ProEB e pondo no lugar o da UAB de 2025, o `bolsistas-uab` o recebe sozinho. Um arquivo que a CAPES substitua no mesmo lugar (mesmo pacote e mesmo trecho no nome) vira uma versão nova do bruto (novo carimbo), e a conversão usa a mais recente. Um segundo arquivo do ProEB no mesmo pacote (por exemplo, o ano-base 2026) entra na coleta sozinho.
- **Não há dicionário próprio.** O metadado do pacote (PDF e catálogo `metadados.capes.gov.br`) descreve a lista de variáveis do Sistema de Gestão de Bolsas (SGB) com os mesmos nomes de coluna deste arquivo (sigla do programa, nível, ano e mês de referência, nome do bolsista, instituição, início e fim da vinculação, CPF descaracterizado, valor da bolsa) e é o que as descrições abaixo seguem; o que vai além dele está marcado como deduzido.

## Conteúdo

- Unidade de análise: o pagamento de uma bolsa a um bolsista (`nome_bolsista`, `cpf_bolsista` mascarado) em um mês (`ano`, `mes`). No arquivo conferido não há linha repetida, e `(cpf_bolsista, nome_bolsista, mes)` é único; nenhuma chave é declarada, porque o CPF é mascarado (9 CPFs mascarados aparecem com mais de um nome) e só há um ano de dados.
- Cobertura real: 2025, um arquivo, 38.580 linhas, os 12 meses (de 2.547 linhas em janeiro a 3.396 em abril). 4.551 pares distintos de CPF mascarado e nome e 151 instituições.
- Programas (`sigla_programa`), por linhas: PROFMAT 9.165, PROFHISTORIA 5.638, PROFLETRAS 4.099, PROFISICA 3.613, PROEF 2.782, PROFEI 2.706, PROFBIO 2.593, PROF-FILO 2.158, PROFARTES 1.760, PROFSOCIO 1.537, PROFGEO 1.178, PROFQUI 1.084 e PROFCIAMB 267.
- Valores: todas as 38.580 linhas valem R$ 2.100 (a soma de 2025 é R$ 81,0 milhões). O início da vinculação vai de 2023 a 2025 e o fim previsto, de 2025 a 2027.
- Nenhuma coluna tem valor vazio.

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/bolsistas-proeb.columns.toml`): nome no lake, nome na fonte, tipo, descrição e unidade. As descrições seguem a lista de variáveis do metadado do pacote, que só traz o nome de cada variável; o que vai além dele (interpretação dos valores) está marcado como deduzido. `ano` é a partição do lake e não é gravada no Parquet.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano` | `AN_REFERENCIA` | inteiro | Ano de referência, com quatro dígitos; é o ano do pagamento da bolsa (deduzido: o metadado do pacote só diz Ano de referência, e o arquivo traz um só valor, 2025). É a origem da partição `ano` do lake: o Parquet não repete a coluna, o valor está no caminho (`ano=AAAA`) e na coluna `ano` de quem lê o dataset. | ano | — |
| `mes` | `ME_REFERENCIA` | inteiro | Mês de referência (do pagamento, como em `ano`), de 1 a 12. A fonte grava com zero à esquerda (01); no lake é inteiro. | mês (1 a 12) | 2025 |
| `sigla_programa` | `SG_PROGRAMA` | texto | Sigla do mestrado profissional em rede nacional a que a bolsa se vincula (PROFMAT, PROFLETRAS, PROFHISTORIA, PROFBIO, PROFISICA, PROFQUI, PROFGEO, PROFEI, PROFARTES, PROFSOCIO, PROF-FILO, PROEF e PROFCIAMB no arquivo conferido de 2025). | — | 2025 |
| `nome_ies` | `NM_ENTIDADE_ENSINO` | texto | Nome da instituição de ensino superior (IES) a que o bolsista está vinculado. | — | 2025 |
| `sigla_ies` | `SG_ENTIDADE_ENSINO` | texto | Sigla da instituição de ensino superior; pode trazer o campus (por exemplo, UFPB-JOÃO PESSOA). | — | 2025 |
| `nome_bolsista` | `NM_BOLSISTA` | texto | Nome completo do bolsista (pessoa física), em maiúsculas, como a fonte publica. | — | 2025 |
| `cpf_bolsista` | `NR_DOCUMENTO_BOLSISTA` | texto | CPF do bolsista, parcialmente mascarado pela fonte (formato ***.999.999-**: só os seis dígitos do meio). O valor é mantido como veio. | — | 2025 |
| `nome_nivel` | `NM_NIVEL` | texto | Nível do curso a que a bolsa se vincula; vale sempre MESTRADO PROFISSIONAL no arquivo conferido. | — | 2025 |
| `ano_inicio_bolsa` | `AN_INICIO_BOLSA` | inteiro | Ano de início da vinculação do bolsista, segundo o metadado do pacote (Ano de Início da Vinculação do Bolsista). Pode ser anterior ao ano de referência (vínculos que seguem pagos). | ano | 2025 |
| `mes_inicio_bolsa` | `ME_INICIO_BOLSA` | inteiro | Mês de início da vinculação do bolsista, de 1 a 12. | mês (1 a 12) | 2025 |
| `ano_fim_bolsa` | `AN_FIM_BOLSA` | inteiro | Ano de fim da vinculação do bolsista, segundo o metadado do pacote; os valores conferidos vão de 2025 a 2027, então é o fim previsto, e pode ser posterior ao ano de referência. | ano | 2025 |
| `mes_fim_bolsa` | `ME_FIM_BOLSA` | inteiro | Mês de fim (previsto) da vinculação do bolsista, de 1 a 12. | mês (1 a 12) | 2025 |
| `valor_pagamento` | `VL_BOLSISTA_PAGAMENTO` | decimal | Valor pago ao bolsista no mês de referência, em reais (a fonte não traz a moeda neste arquivo; deduzido). A fonte grava com quatro casas (2100.0000); no arquivo conferido todas as linhas valem R$ 2.100. O metadado do pacote não diz se é valor bruto ou líquido nem se é o pago ou o devido. | R$ | 2025 |

## No lake

- Dataset `capes/bolsistas-proeb`, particionado por `ano`, um Parquet por arquivo de origem e ano.
- O Parquet é tipado (veja a tabela Variáveis): `ano`, `mes` e as colunas de início e fim da vinculação são inteiros, `valor_pagamento` é decimal com duas casas (`decimal(18,2)`, em reais; a fonte grava `2100.0000`); o resto é texto.
- O CSV é lido em UTF-8 e, se não for UTF-8 válido, em Windows-1252 (o arquivo conferido caiu no segundo caso).
- Os nomes e os tipos vêm do contrato de colunas do fetcher. Uma coluna nova na fonte faz a conversão do arquivo falhar, com o nome dela na mensagem, até o contrato declará-la.
- A partição `ano` vem da coluna do ano de referência (`AN_REFERENCIA`) de cada linha, e a coluna `ano` do contrato é a própria partição: o Parquet não a repete. Linha sem ano vai para a partição de quarentena (`ano=__HIVE_DEFAULT_PARTITION__`); um ano que não é número derruba a conversão do arquivo.
- O CPF e o nome são gravados como a fonte os publica (o CPF já vem mascarado); o lake não filtra nem mascara mais nada.
- O esquema de referência (`bolsistas-proeb.schema.json`) tem 12 colunas, gerado de uma conversão de teste do arquivo.
- `valor_pagamento` não tolera valor que não seja número: uma linha inválida derruba a conversão do arquivo, com o valor na mensagem, em vez de virar nulo.

## Cuidados de uso

- **Arquivo da UAB com nome de ProEB.** Se a coluna `SG_PROGRAMA` do arquivo trouxer `UAB`, a conversão o recusa com a causa: os dois conjuntos têm cabeçalhos parecidos e não se misturam no lake. Um arquivo sem uma coluna que o layout de 2025 traz também é recusado.
- **É só 2025.** Não há dado do ProEB de 2023 e 2024 na fonte, e os arquivos de 2013 a 2022 do tema próprio do ProEB não são coletados (layout diferente: sem CPF e sem valor). Não compare este dataset com anos anteriores sem antes conferir o programa e o layout.
- **O arquivo mora no pacote da UAB.** Quem procurar o ProEB no tema do ProEB do portal não o encontra; e o arquivo não é da UAB, mesmo estando no pacote dela.
- **O CPF mascarado não identifica a pessoa.** O formato `***.999.999-**` guarda só os seis dígitos do meio; 9 dos 4.542 CPFs mascarados aparecem com mais de um nome. Para contar bolsistas, combine `cpf_bolsista` e `nome_bolsista`; nenhum dos dois sozinho é identificador.
- **O valor é único.** Todas as linhas valem R$ 2.100,00. O metadado do pacote não diz se `valor_pagamento` é o valor pago ou o devido, nem se é bruto.
- **Início e fim da vinculação** (`ano_inicio_bolsa`, `ano_fim_bolsa`): o fim vai até 2027, então é uma previsão, não o término registrado.
- **Tamanho.** O arquivo bruto tem cerca de 6 MB e o lake, 0,3 MB em Parquet.

## Exemplos

Valor pago e número de bolsistas por programa e mês:

```python
import polars as pl

bolsas = (
    pl.scan_parquet(
        "lake/capes/bolsistas-proeb/ano=*/*.parquet",
        hive_partitioning=True,
    )
    .group_by("ano", "mes", "sigla_programa")
    .agg(
        pl.col("valor_pagamento").sum().alias("valor_pago_reais"),
        pl.struct("cpf_bolsista", "nome_bolsista").n_unique().alias("bolsistas"),
    )
    .sort("ano", "mes", "sigla_programa")
    .collect()
)
```

## Referências

- Pacote que publica o arquivo (bolsistas da UAB 2023 a 2025): https://dadosabertos.capes.gov.br/dataset/2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab
- Pacotes do tema próprio do ProEB (2013 a 2022, não coletados): https://dadosabertos.capes.gov.br/dataset/2021-a-2022-bolsas-dos-mestrados-profissionais-em-rede-nacional-proeb, https://dadosabertos.capes.gov.br/dataset/2017-a-2020-bolsas-dos-mestrados-profissionais-em-rede-nacional-proeb e https://dadosabertos.capes.gov.br/dataset/2013-a-2016-bolsas-dos-mestrados-profissionais-em-rede-nacional-proeb
- Metadados (lista de variáveis do pacote): https://metadados.capes.gov.br/index.php/catalog/318
