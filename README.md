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
quantilica capes catalogo uab
quantilica capes discover

# Verificar novos arquivos e frescor
quantilica capes check

# Sincronizar arquivos para o diretório local bruto
quantilica capes sync -o /data/capes

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica capes convert -i /data/capes --lake /data/lake
```

## Parquet tipado e contrato de colunas

O lake de `teses`, `programas`, `cursos`, `bolsistas-uab`, `bolsistas-proeb`, `ofertas-uab`, `contratos` e `licitacoes` é **tipado**, com nomes descritivos em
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
`bolsistas-uab` tem quatro layouts (o CPF aparece com três cabeçalhos), `bolsistas-proeb` um,
`ofertas-uab` quatro (separador vírgula até 2020 e ponto e vírgula depois; contagens de alunos
em `int64`; a marca de formação de professores, `SIM`/`NÃO` e `S`/`N`, vira lógica),
`contratos` cinco edições (valor em quatro formas: `$1,234.56`, `1234.56`, `R$ 1.234,56` e
`R$ 1,234.56`) e `licitacoes` duas.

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
  Nos cinco datasets novos, o valor monetário e o lógico não têm tolerância (qualquer valor
  inválido derruba o arquivo), e a coluna que todos os layouts trazem é obrigatória.
- Nos cinco datasets novos (`bolsistas-uab`, `bolsistas-proeb`, `ofertas-uab`, `contratos` e
  `licitacoes`), dois arquivos que dividem um ano e trazem linhas inteiramente idênticas não
  são gravados juntos: o segundo é recusado, com os dois nomes, o ano e a contagem na mensagem
  (dividir o ano sem linha em comum, como `contratos` em 2020, converte normalmente). O que
  fica é o primeiro arquivo na ordem dos caminhos, não necessariamente o mais novo, e o recusado
  perde também as linhas que não se repetem: retire do bruto a edição que não vale e reconverta.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos,
  sem `--force`; um lake gerado por versões anteriores é reconvertido na primeira execução do `convert`.

## Cobertura do catálogo

O CKAN da CAPES publica 91 pacotes (2026-12-25), fatias por era de 28 temas.
O catálogo cobre os 91, em 16 grupos.

| Grupo | Temas | Pacotes | R1 (baixa) | Listado |
|---|---:|---:|---:|---:|
| teses | 1 | 4 | 4 | 0 |
| programas | 1 | 3 | 3 | 0 |
| cursos | 1 | 3 | 3 | 0 |
| bolsistas-uab | 1 | 4 | 4 | 0 |
| ofertas-uab | 1 | 4 | 4 | 0 |
| bolsistas-proeb | 0 | 0 | 0 | 0 |
| contratos | 1 | 4 | 4 | 0 |
| licitacoes | 1 | 1 | 1 | 0 |
| pessoas | 2 | 8 | 0 | 8 |
| producao | 3 | 16 | 0 | 16 |
| projetos | 3 | 11 | 0 | 11 |
| bolsas | 5 | 13 | 0 | 13 |
| formacao-professores | 4 | 8 | 0 | 8 |
| fomento | 2 | 4 | 0 | 4 |
| periodicos | 1 | 5 | 0 | 5 |
| gestao | 1 | 3 | 0 | 3 |

`list` e `sync` operam só no tier R1 (23 pacotes, mais o arquivo do ProEB, que mora num deles). Os pacotes listados (68) são catalogados e não baixam. O `bolsistas-proeb` não tem tema nem pacote próprios: coleta o CSV do ProEB que a fonte publica dentro do pacote de `bolsistas-uab` 2023 a 2025, e por isso aparece com zeros na tabela.

Cada era de um tema é um pacote do CKAN. Em teses, programas e cursos a lista de pacotes
é fixa (`constants.py`); em `bolsistas-uab`, `ofertas-uab`, `contratos` e `licitacoes` **as eras são
descobertas pelo tema** (uma consulta `package_search` no grupo CKAN do tema), então uma
era nova que a CAPES publicar entra na coleta sem mudar o código, e o `discover` avisa
que o catálogo estático ficou para trás. Um tema que não devolve nenhum pacote é erro,
nunca uma coleta vazia. O CSV "2025" do pacote de bolsistas da UAB 2023 a 2025 é de outro
programa (ProEB): fica fora de `bolsistas-uab` e é coletado em `bolsistas-proeb`, cujo
catálogo aponta para ele explicitamente (pacote e trecho do nome do arquivo). Se a CAPES
mover, renomear ou corrigir esse arquivo, o `discover` acusa a origem ausente e a coleta
de `bolsistas-proeb` não lista nada; veja
[docs/datasets/bolsistas-proeb.md](docs/datasets/bolsistas-proeb.md) e
[docs/datasets/bolsistas-uab.md](docs/datasets/bolsistas-uab.md). O servidor da CAPES é lento
(`package_list` em ~130 s); os comandos que consultam o CKAN podem demorar.

**A falha de um grupo descoberto não derruba os outros.** Se a consulta ao CKAN de
`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes` ou `bolsistas-proeb` falha
(portal em 503, tema sem pacotes, arquivo do ProEB renomeado), os demais grupos, em especial
teses, programas e cursos, seguem listados e baixados. O grupo que falhou fica visível: o erro
com a causa vai ao log e à saída, o resumo (`--summary-json`) traz um erro
`descoberta:<grupo>` e o `sync` sai com o código 3 de coleta parcial, também na noite sem
arquivo novo (os outros grupos foram verificados e estão em dia). Sai 1 só quando nenhum
grupo foi verificado: o grupo pedido sozinho falhou, ou todos falharam. O `check` grava no
plano um item `skip-unavailable` com motivo `listing-error`, que o `sync --from-plan` conta
como erro, com a mesma regra de saída (com e sem `--force`, com e sem `--dry-run`); o resumo
JSON diz `partial`, não `failed`. Os grupos de lista fixa (teses, programas e cursos) seguem
falhando alto.

**Custo de uma execução.** Listar o que baixar de todos os grupos que baixam (`sync` ou `check` sem grupo) faz 14 chamadas ao CKAN: um `package_search` por tema descoberto (4: bolsistas da UAB, ofertas da UAB, contratos e licitações) e um `package_show` por pacote de lista fixa (10: 4 de teses, 3 de programas e 3 de cursos). O ProEB reaproveita o pacote que a busca de bolsistas da UAB já trouxe; pedido sozinho, ele faz um `package_show`. Cada arquivo ainda leva um `HEAD` de frescor. Na primeira execução os cinco datasets novos baixam cerca de 288 MB (os 33 arquivos, dos quais 277 MB são os 12 de bolsistas da UAB); as seguintes só baixam o que mudou na fonte.

## Rede: IPv4 por padrão

O servidor da CAPES entrega 12 a 15 MB/s por IPv4 e 1 a 2 MB/s por IPv6, e o
httpx prefere IPv6. Por isso as conexões saem por IPv4. A variável
`CAPES_ADDRESS_FAMILY` muda isso: `ipv4` (padrão), `ipv6` ou `auto` (deixa o
sistema escolher). Na biblioteca, `CapesClient(address_family="auto")` vence a
variável.

## Dados pessoais

`bolsistas-uab` e `bolsistas-proeb` trazem o nome e o CPF (já mascarado pela fonte,
`***.999.999-**`) de pessoas físicas, `contratos` traz nome e CNPJ de contratadas que podem ser
empresários individuais, e `ofertas-uab` traz o e-mail e o telefone de contato dos polos, que
podem ser de uma pessoa. O fetcher baixa o que a fonte publica e o lake espelha sem mascarar; a
página de cada dataset em `docs/datasets/` lista as colunas com dado pessoal. Tratamento
na exibição é decisão de quem usa o dado.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
