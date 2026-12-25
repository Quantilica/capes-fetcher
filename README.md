# capes-fetcher

[![CI](https://github.com/Quantilica/capes-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/capes-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos de **Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES)** (`capes`), parte do ecossistema [Quantilica](https://quantilica.com).

## Instalação

### Via CLI Quantilica (recomendado)

```bash
quantilica install capes
```

Para instalar com suporte à conversão Parquet Lake:

```bash
quantilica install capes --extra analysis
```

### Como biblioteca Python

```bash
uv add capes-fetcher --index https://index.quantilica.com/simple/
```

Com o extra de análise analítica:

```bash
uv add 'capes-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Uso via CLI

```bash
# Listar conjuntos disponíveis
quantilica capes list

# Catálogo completo (R1 + listados) e descoberta de novidades na fonte
quantilica capes catalogo bolsistas-uab
quantilica capes discover

# Verificar novos arquivos e frescor
quantilica capes check

# Sincronizar arquivos para o diretório local bruto
quantilica capes sync -o /data/capes

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica capes convert -i /data/capes --lake /data/lake
```

## Parquet tipado e contrato de colunas

O lake de `teses`, `programas`, `cursos`, `bolsistas-uab`, `contratos` e `licitacoes` é **tipado**, com nomes descritivos em
português (`NM_GRAU_CURSO` → `nome_grau_curso`, `SG_UF_PROGRAMA` → `sigla_uf`,
`CD_CURSO_PPG` → `codigo_curso`). `ano_base` e o ano de início do programa são `int32`, as
páginas são `int64`, a data da situação de cursos e programas é `timestamp`, os indicadores (`IN_REDE`, `IN_ORIENT_PARTICIPOU_BANCA`...)
são lógicos, e códigos e identificadores continuam texto (zeros à esquerda preservados).
As datas de situação de cursos e programas são `timestamp`; em `teses`, a matrícula é `date` e
a defesa e o início e o fim de área e de linha são `timestamp`, com uma lista de formatos no
contrato (um por forma que a fonte usa: `DD/MM/AAAA [HH:MM:SS]`, `DD/mmm/AA` e
`DDMMMAAAA[:HH:MM:SS]`). Em `teses`, `programas` e `cursos` nenhuma data fica como texto.
Em `contratos` e `licitacoes` as datas de vigência e de publicação **ficam como texto**: a fonte
mistura `D/M/AAAA` e `M/D/AAAA` na mesma coluna, com a mesma forma, e o fetcher não adivinha a
ordem do dia e do mês (o ano de quatro dígitos vale em qualquer uma e define a partição).
`bolsistas-uab` tem quatro layouts (o CPF aparece com três cabeçalhos), `contratos` cinco
edições (valor em quatro formas: `$1,234.56`, `1234.56`, `R$ 1.234,56` e `R$ 1,234.56`) e
`licitacoes` duas.

Cada dataset tem um contrato de colunas, um arquivo `contratos/<dataset_id>.columns.toml`
empacotado com o fetcher. Ele é a fonte única de nomes e tipos: diz o nome da coluna no
lake, o nome (ou nomes, um por layout da fonte, incluindo os sinônimos de cabeçalho que o
conversor anterior reconhecia) na fonte, o tipo, as sentinelas que viram nulo e a descrição
e a unidade que alimentam a documentação. O conversor o lê por
`capes_fetcher.lake.contrato(dataset_id)`; o rodapé do Parquet registra
`quantilica.schema_version`, `quantilica.contract.version` e a contagem de valores que
viraram nulo por falha de conversão (`quantilica.cast_nulls`).

- Os layouts da fonte mudam com os anos (três em `teses`, dois em `programas`, um em
  `cursos`, quatro em `bolsistas-uab`, cinco em `contratos` e um em `licitacoes`): cada conceito é uma só coluna, com os cabeçalhos de todos os layouts em
  `nome_na_fonte` (`Regiao` e `NM_REGIAO` dão `nome_regiao`), e a coluna que o layout de um
  arquivo não tem não é gravada naquele Parquet (consta em `quantilica.missing_columns` no rodapé; leia com união por nome para vê-la nula). Um arquivo com dois cabeçalhos do mesmo conceito
  falha na conversão.
- Uma coluna do CSV que o contrato não declara **faz a conversão do arquivo falhar**, com o
  nome da coluna na mensagem: declare-a no contrato (e suba `contract_version`) antes de
  reconverter.
- Um valor que não converte para o tipo derruba o arquivo quando passa de 0,1% das linhas;
  abaixo disso vira nulo e é contado no rodapé. Um ano-base que não é número derruba a
  conversão do arquivo; o ano-base vazio vai para a partição de quarentena.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos,
  sem `--force`; um lake gerado por versões anteriores é reconvertido na primeira rodada.

## Cobertura do catálogo

O CKAN da CAPES publica 91 pacotes (2026-12-25), fatias por era de 28 temas.
O catálogo cobre os 91, em 14 grupos.

| Grupo | Temas | Pacotes | R1 (baixa) | Listado |
|---|---:|---:|---:|---:|
| teses | 1 | 4 | 4 | 0 |
| programas | 1 | 3 | 3 | 0 |
| cursos | 1 | 3 | 3 | 0 |
| bolsistas-uab | 1 | 4 | 4 | 0 |
| contratos | 1 | 4 | 4 | 0 |
| licitacoes | 1 | 1 | 1 | 0 |
| pessoas | 2 | 8 | 0 | 8 |
| producao | 3 | 16 | 0 | 16 |
| projetos | 3 | 11 | 0 | 11 |
| bolsas | 6 | 17 | 0 | 17 |
| formacao-professores | 4 | 8 | 0 | 8 |
| fomento | 2 | 4 | 0 | 4 |
| periodicos | 1 | 5 | 0 | 5 |
| gestao | 1 | 3 | 0 | 3 |

`list` e `sync` operam só no tier R1 (19 pacotes). Os pacotes listados (72) são catalogados e não baixam.

Cada era de um tema é um pacote do CKAN. Em teses, programas e cursos a lista de pacotes
é fixa (`constants.py`); em `bolsistas-uab`, `contratos` e `licitacoes` **as eras são
descobertas pelo tema** (uma consulta `package_search` no grupo CKAN do tema), então uma
era nova que a CAPES publicar entra na coleta sem mudar o código, e o `discover` avisa
que o catálogo estático ficou para trás. Um tema que não devolve nenhum pacote é erro,
nunca uma coleta vazia. O CSV "2025" do pacote de bolsistas da UAB 2023 a 2025 é de outro
programa (ProEB) e fica fora da coleta, com aviso; veja
[docs/datasets/bolsistas-uab.md](docs/datasets/bolsistas-uab.md). O servidor da CAPES é lento
(`package_list` em ~130 s); os comandos que consultam o CKAN podem demorar.

## Rede: IPv4 por padrão

O servidor da CAPES entrega 12 a 15 MB/s por IPv4 e 1 a 2 MB/s por IPv6, e o
httpx prefere IPv6. Por isso as conexões saem por IPv4. A variável
`CAPES_ADDRESS_FAMILY` muda isso: `ipv4` (padrão), `ipv6` ou `auto` (deixa o
sistema escolher). Na biblioteca, `CapesClient(address_family="auto")` vence a
variável.

## Dados pessoais

`bolsistas-uab` traz o nome e o CPF (já mascarado pela fonte, `***.999.999-**`) de pessoas
físicas, e `contratos` traz nome e CNPJ de contratadas que podem ser empresários
individuais. O fetcher baixa o que a fonte publica e o lake espelha sem mascarar; a
página de cada dataset em `docs/datasets/` lista as colunas com dado pessoal. Tratamento
na exibição é decisão de quem usa o dado.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
