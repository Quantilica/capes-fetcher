---
dataset:
  id: licitacoes
  fonte: capes
  titulo: Licitações da CAPES
  resumo: Processos de contratação (licitações, dispensas e inexigibilidades) da CAPES para aquisição de bens e serviços, um por linha, com a data de publicação, a modalidade, o identificador no PNCP e os valores estimado e homologado, de 2023 a 2025.
  orgao: Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Gestão (DGES)
  pagina_oficial: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-licitacoes-da-capes
  licenca: "Creative Commons Attribution (CC BY), conforme o pacote de licitações no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by"
  periodicidade: por período, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência
  cobertura: {inicio: "2023", fim: em-curso}
  unidade: uma contratação homologada pela CAPES (licitação, dispensa ou inexigibilidade)
  granularidade: {espacial: nenhuma (órgão único; duas unidades administrativas), temporal: data de publicação}
  formato_bruto: "CSV por período (duas edições: 2023 e 2024; 2025 e 2026), separador ponto e vírgula, UTF-8 sem BOM, uma linha de cabeçalho, nove colunas"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 9}
  unidades_de_medida:
    valor_estimado: R$
    valor_total: R$
  dados_pessoais: nenhum
  eras:
    - {desde: "2023-01", mudanca: "Edição 2023 e 2024: data de publicação em DD/MM/AAAA; 12 contratações sem registro no PNCP (identificador -)"}
    - {desde: "2025-01", mudanca: "Edição 2025 e 2026: data de publicação com duas formas na mesma coluna (DD/MM/AAAA com um espaço antes e M/D/AAAA sem zero à esquerda); o identificador no PNCP só tem a forma com hífens"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.6.4
---

# Licitações da CAPES

## Resumo

Registro das contratações que a CAPES homologou para comprar bens e contratar serviços: pregões eletrônicos, dispensas de licitação, inexigibilidades e adesões a atas de registro de preços. Cada linha traz a data de publicação, o identificador da contratação no Portal Nacional de Contratações Públicas (PNCP), a modalidade, o valor estimado e o valor total homologado. A CAPES a produz a partir de planilhas da Diretoria de Gestão e a publica por período. Serve para ver quanto e como a CAPES contrata. O fornecedor não consta do arquivo (para os contratos, veja `contratos`).

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `capes/licitacoes` |
| Órgão | Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), Diretoria de Gestão (DGES) |
| Página oficial | https://dadosabertos.capes.gov.br/dataset/2023-a-2025-licitacoes-da-capes |
| Licença | Creative Commons Attribution (CC BY), conforme o pacote de licitações no portal de dados abertos da CAPES: http://www.opendefinition.org/licenses/cc-by |
| Periodicidade | por período, conforme o Plano de Dados Abertos (PDA) da CAPES; os metadados não fixam uma frequência |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | uma contratação homologada pela CAPES (licitação, dispensa ou inexigibilidade) |
| Granularidade | espacial: nenhuma (órgão único; duas unidades administrativas); temporal: data de publicação |
| Formato bruto | CSV por período (duas edições: 2023 e 2024; 2025 e 2026), separador ponto e vírgula, UTF-8 sem BOM, uma linha de cabeçalho, nove colunas |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `valor_estimado`: R$; `valor_total`: R$ |
| Dados pessoais | nenhum |
| Eras | 2023-01: Edição 2023 e 2024: data de publicação em DD/MM/AAAA; 12 contratações sem registro no PNCP (identificador -); 2025-01: Edição 2025 e 2026: data de publicação com duas formas na mesma coluna (DD/MM/AAAA com um espaço antes e M/D/AAAA sem zero à esquerda); o identificador no PNCP só tem a forma com hífens |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.6.4 |

## Origem e coleta

- O fetcher baixa os CSVs do pacote "Licitações da CAPES" do portal de dados abertos, **descobertos pelo tema** no CKAN (grupo `licitacoes-da-capes`). Só há uma era publicada (2023 a 2025), com dois CSVs: 2023 e 2024; 2025 e 2026. Uma era nova do tema entra na coleta sem mudança no fetcher.
- No bruto, cada arquivo é `licitacoes_<AAAA>@<AAAAMMDD>.csv`: `AAAA` é o primeiro ano do período do recurso (2023 e 2025) e o sufixo é a data da última modificação do arquivo na fonte.
- O pacote traz também o PDF de metadados; ele não é baixado.

## Conteúdo

- Unidade de análise: uma contratação, com `codigo_contratacao_pncp` quando registrada no PNCP (16 das 169 linhas não têm). O mesmo código aparece em mais de uma linha em 2 casos.
- Cobertura real: 2023 a 2025, 2 arquivos, 169 linhas: 118 (2023 e 2024) e 51 (2025). No lake, por ano de publicação: 42 (2023), 76 (2024) e 51 (2025). A edição "2025 e 2026" só tem datas de 2025.
- Modalidades: Inexigibilidade de Licitacao (99), Dispensa de Licitacao (30), Pregao Eletronico (28) e Adesao a Ata (12). A situação da compra é sempre Homologado e o órgão sempre CAPES; as unidades gestoras são duas (154003 e 154004).
- O metadado oficial diz 54 casos, e os arquivos trazem 118 e 51 linhas; o texto do metadado também repete o universo dos contratos ("contratos administrativos firmados pela CAPES com empresas fornecedoras").
- Layout: o mesmo cabeçalho de nove colunas nas duas edições; muda só a forma da data.

## Variáveis

A tabela deriva do contrato de colunas do fetcher (`contratos/licitacoes.columns.toml`): nome no lake, nome na fonte, tipo, descrição e unidade. As descrições seguem a lista de variáveis do metadado oficial; o que vai além dele está marcado como deduzido. A coluna "Período" vem do esquema de referência, gerado de uma conversão de teste dos 2 arquivos, e mostra os anos de publicação em que cada coluna existe.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `publicacao_texto` | `DT_PUBLICACAO` | texto | Data de publicação da contratação, em texto, como a fonte publica (por isso o nome não começa por data_, que no lake é reservado a colunas do tipo data). A edição de 2023 e 2024 usa DD/MM/AAAA; a de 2025 e 2026 mistura DD/MM/AAAA (com um espaço antes) e M/D/AAAA (sem zero à esquerda), e o dia e o mês das linhas com os dois valores até 12 não se distinguem com segurança. Por isso não é convertido para data; o ano (quatro dígitos) é sempre o mesmo nas duas leituras e é a origem da partição `ano` do lake. | — | 2023 a 2025 |
| `codigo_contratacao_pncp` | `ID_CONTRATACAO_PNCP` | texto | Identificador da contratação no Portal Nacional de Contratações Públicas (PNCP), no formato CNPJ-1-sequencial/ano (14 dígitos, hífen, 1, hífen, sequencial e ano). A fonte usa - quando a contratação não tem registro no PNCP (vira nulo), e nas linhas do SIASGnet de 2023 e 2024 traz um número sem hífens (13 ou 14 dígitos, barra e sequencial); mantido como veio. | — | 2023 a 2025 |
| `sistema_origem_informacao` | `ST_INFORMACAO` | texto | Sistema de origem da informação, segundo o metadado oficial (Sistema de origem da informação): PNCP ou SIASGnet; a fonte usa - quando não há, e vira nulo. | — | 2023 a 2025 |
| `orgao_contratacao` | `OG_CONTRATACAO` | texto | Órgão responsável pela contratação; nos arquivos conferidos vale sempre CAPES. | — | 2023 a 2025 |
| `codigo_uasg` | `UG` | texto | Código da Unidade Administrativa de Serviços Gerais (UASG) da contratação, com 6 dígitos (nos arquivos conferidos, 154003 e 154004), guardado como texto. O cabeçalho da fonte é UG; o metadado oficial a chama de UASG. | — | 2023 a 2025 |
| `modalidade_licitacao` | `MD_LICITACAO` | texto | Modalidade da licitação ou forma de contratação (Pregao Eletronico, Dispensa de Licitacao, Inexigibilidade de Licitacao, Adesao a Ata), sem acentos, como a fonte publica. | — | 2023 a 2025 |
| `valor_estimado` | `VL_ESTIMADO` | decimal | Valor total estimado da contratação, em reais (o metadado oficial não diz a moeda; as duas edições trazem valores em reais, deduzido do órgão e da ordem de grandeza). | R$ | 2023 a 2025 |
| `valor_total` | `VL_TOTAL` | decimal | Valor total homologado na licitação, em reais (o metadado oficial não diz a moeda; deduzido como em `valor_estimado`). | R$ | 2023 a 2025 |
| `status_compra` | `ST_COMPRA` | texto | Situação da compra; nos arquivos conferidos vale sempre Homologado. | — | 2023 a 2025 |

## No lake

- Dataset `capes/licitacoes`, particionado por `ano` (o ano da data de publicação), um Parquet por arquivo de origem e ano: o arquivo de 2023 e 2024 grava duas partições.
- O Parquet é tipado: os valores são `decimal(18,2)` em reais; o resto é texto, inclusive a data de publicação e os códigos.
- **A data de publicação fica como texto** (`publicacao_texto`). A edição de 2025 e 2026 mistura `DD/MM/AAAA` (com um espaço antes, 20 das 51 linhas) e `M/D/AAAA` (31 linhas, sem zero à esquerda); nas linhas em que os dois números são 12 ou menos, a ordem do dia e do mês não se decide com segurança, e a conversão não adivinha. O ano (quatro dígitos) vale nas duas formas e define a partição. O nome da coluna não começa por `data_` porque, no lake, esse prefixo é reservado a colunas do tipo data.
- `ID_CONTRATACAO_PNCP` e `ST_INFORMACAO` usam `-` quando não há valor; o `-` vira nulo.
- Os valores usam ponto decimal; um valor com vírgula derruba o arquivo, com a coluna na mensagem.
- O CSV é lido em UTF-8 (com ou sem BOM; os conferidos não têm) e, se não for UTF-8 válido, em Windows-1252.
- A partição `ano` vem do ano de `publicacao_texto`; linha sem data vai para a partição de quarentena.
- O esquema de referência (`licitacoes.schema.json`) tem 9 colunas, gerado de uma conversão de teste dos 2 arquivos.
- `valor_estimado` e `valor_total` não toleram valor que não seja número: uma linha inválida derruba a conversão do arquivo, com o valor na mensagem, em vez de virar nulo. O valor vazio continua nulo; o `-`, sentinela declarada, só vale para o identificador do PNCP e o sistema de origem.

## Cuidados de uso

- **Valor estimado e valor homologado.** `valor_total` é o valor total homologado na licitação, e `valor_estimado` o estimado para a contratação; em 4 das 169 linhas o homologado é maior que o estimado. Nenhum valor é zero. O valor é o do processo inteiro, que pode somar vários itens.
- **Contratação sem identificador.** 16 linhas não têm `codigo_contratacao_pncp`: 12 delas também não têm `sistema_origem_informacao` (ambos com `-` na fonte) e 4 vêm do SIASGnet. Os dois campos vazios não são independentes: toda linha sem sistema também está sem identificador.
- **Dois formatos de identificador.** 143 linhas têm o código no formato `CNPJ-1-sequencial/ano` (14 dígitos, `-1-`, sequencial, ano), todas do PNCP; 10 têm `CNPJ/sequencial` sem hífens, com 13 ou 14 dígitos antes da barra, todas do SIASGnet (2023 e 2024). Mantidos como a fonte publica.
- **Unidade gestora.** O cabeçalho da fonte é `UG`, e o metadado oficial a chama de UASG; o lake a nomeia `codigo_uasg`.
- **Sem fornecedor.** O arquivo não diz quem foi contratado. Para o fornecedor e a vigência, use os contratos, que não se ligam a esta tabela por uma chave publicada.
- **Modalidades sem acento.** `Pregao Eletronico`, `Dispensa de Licitacao` e `Adesao a Ata`, como a fonte grava.

## Exemplos

Valor homologado por ano de publicação e modalidade:

```python
import polars as pl

licitacoes = (
    pl.scan_parquet(
        "lake/capes/licitacoes/ano=*/*.parquet",
        hive_partitioning=True,
    )
    .group_by("ano", "modalidade_licitacao")
    .agg(
        pl.len().alias("contratacoes"),
        pl.col("valor_total").sum().alias("valor_homologado_reais"),
    )
    .sort("ano", "modalidade_licitacao")
    .collect()
)
```

## Referências

- Pacote 2023 a 2025: https://dadosabertos.capes.gov.br/dataset/2023-a-2025-licitacoes-da-capes
- Metadados (dicionário de variáveis): https://metadados.capes.gov.br/index.php/catalog/322
