# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado

- Bolsistas da UAB, ofertas de cursos da UAB, bolsistas do ProEB, contratos e licitações da CAPES passam a baixar, em todas as eras que o portal publica (tier `r1`). São cinco grupos novos, um por dataset: `bolsistas-uab` (4 pacotes, tema `indicadores-de-bolsas-auxilios-e-projetos-da-ded-capes`, 2013 a 2025), `ofertas-uab` (4 pacotes, tema `programa-universidade-aberta-do-brasil-uab`, 2013 a 2025), `contratos` (4 pacotes, tema `contratos-realizados-pela-capes`, 2013 a 2025), `licitacoes` (1 pacote, tema `licitacoes-da-capes`, 2023 a 2025) e `bolsistas-proeb` (um arquivo, veja abaixo). Os pacotes saem dos grupos `fomento`, `gestao` e `bolsas`, que seguem só com os pacotes listados; os apelidos `bolsas-e-fomento` e `institucional` passam a incluir os novos, e o apelido `uab` junta `bolsistas-uab` e `ofertas-uab`. A coleta **descobre as eras pelo tema** (uma consulta `package_search` no grupo CKAN do tema), em vez de uma lista fixa de pacotes: uma era nova que a CAPES publicar entra na coleta sem mudar o código, e o `discover` continua avisando que o catálogo estático ficou para trás. Tema sem nenhum pacote é erro (nunca coleta vazia); pacote do catálogo que saiu do tema é só aviso. No bruto, cada arquivo é `<dataset>/<dataset>_<AAAA>@<AAAAMMDD>.csv`, em que `AAAA` é o primeiro ano do recurso.
- `bolsistas-proeb`: o CSV do ano-base 2025 do pacote `2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab` (arquivo `br-capes-bolsas-proeb-2025-2026-10-01.csv`) traz bolsistas do ProEB (mestrados profissionais em rede), não da UAB. Fica fora de `bolsistas-uab` (o aviso desse arquivo passa a nível informativo e diz onde ele é coletado) e é coletado no dataset próprio `bolsistas-proeb`, um ano único (2025) que a fonte publica dentro do pacote da UAB. O catálogo aponta para ele explicitamente (`catalog.ORIGENS`: o pacote e o trecho `proeb` no nome do arquivo), sem tema nem pacote próprios; se a CAPES mover, renomear ou corrigir o arquivo, a coleta de `bolsistas-proeb` fica sem entradas, com a causa no erro (nunca coleta vazia), e o `discover` acusa a origem ausente (`ORIGEM AUSENTE`, ou `missing_origins` na saída JSON, que conta como mudança). Os pacotes do tema próprio do ProEB (2013 a 2022) seguem listados, sem download.
- Conversão para o lake de cinco datasets novos, cada um com contrato de colunas tipado (`src/capes_fetcher/contratos/<dataset>.columns.toml`), página e esquema de referência em `docs/datasets/`:
  - `bolsistas-uab` (20 colunas no contrato, 19 no Parquet; 12 arquivos de 2013 a 2024, 2.188.637 linhas): quatro layouts da fonte; o CPF tem três cabeçalhos (`CPF_BOLSISTA`, `NR_CPF_BOLSISTA`, `NR_DOCUMENTO_BOLSISTA`) e dá uma coluna só; o mês vem com e sem zero à esquerda; programa, nível, UF e vinculação só existem de 2024. A partição `ano` vem do ano de referência de cada linha. Dado pessoal: nome e CPF mascarado pela fonte, espelhados.
  - `bolsistas-proeb` (13 colunas no contrato, 12 no Parquet; 1 arquivo, 2025, 38.580 linhas): um só layout, com o valor (`decimal(18,2)`, sempre R$ 2.100) e o CPF mascarado; a partição vem do ano de referência. Dado pessoal: nome e CPF mascarado pela fonte, espelhados.
  - `ofertas-uab` (35 colunas; 13 arquivos de 2013 a 2025, 24.240 linhas): as ofertas de cursos do Programa UAB por instituição, curso e polo, com a contagem de alunos por situação. Os quatro pacotes são eras do mesmo conjunto (não há tabelas separadas de instituições, cursos e alunos). Quatro layouts (separador vírgula até 2020 e ponto e vírgula depois); `QT_FORMADO` e `QT_FORMADOS` dão uma coluna; a marca de formação de professores (`SIM`/`NÃO` e `S`/`N`) vira lógica; o código do polo é texto. As contagens que trocam de nome e de definição em 2024 (cadastrados por ingressantes, em curso por matriculados) ficam em colunas separadas. A partição `ano` vem do ano de início da oferta. Dado pessoal possível: e-mail e telefone do polo.
  - `contratos` (9 colunas; 5 edições, 2010 a 2025, 558 linhas): o valor tem quatro formas na fonte e vira `decimal(18,2)`; as datas de vigência ficam como texto (D/M/AAAA e M/D/AAAA misturados), e `tipo_contrato` muda de sentido entre as edições. A partição vem do ano de registro do contrato. Dado pessoal: nome e CNPJ da contratada (empresário individual).
  - `licitacoes` (9 colunas; 2 edições, 169 linhas): a data de publicação fica como texto (`publicacao_texto`) e o ano dela define a partição; o `-` vira nulo no identificador do PNCP e no sistema de origem. Sem dado pessoal.
- A coluna do ano que define a partição `ano` passa a ser declarada por dataset (`COLUNA_ANO` em `capes_fetcher.lake`), e o alias do descritor `_dataset.json` deriva do id trocando hífen por sublinhado (`bolsistas_uab`).
- Em `bolsistas-uab` as colunas de ano e mês de referência chamam-se `ano` e `mes`, os nomes do glossário do lake; `ano` é a própria partição e o Parquet não a repete (o valor está no caminho `ano=AAAA`).

### Corrigido

- Nos cinco datasets novos, dois arquivos vigentes que dividem um ano e trazem linhas inteiramente idênticas (a edição copiada com uma linha de outro ano) deixam de dobrar linhas calado: o segundo arquivo é recusado, com os dois nomes, o ano e quantas linhas coincidem na mensagem; o primeiro, que já está no lake, fica como está (é o primeiro na ordem dos caminhos, não necessariamente o mais novo, e o recusado perde também as linhas que não se repetem: a mensagem pede retirar do bruto a edição que não vale). Dividir um ano sem linha em comum segue convertendo (é o caso real de `contratos` em 2020, entre as edições 2017 a 2020 e 2021 a 2022), e linhas repetidas dentro de um mesmo arquivo não contam. `teses`, `programas` e `cursos` ficam como estavam.
- Documentação: a página de `contratos` diz como ler o lake com união por nome de coluna (a `moeda` só existe em 2021 e 2022) e descreve os valores de `cnpj_empresa` que não são CNPJ (códigos `EX` com letras em 2025, como `EX00EBSCO` e `EXTAYLOR1`; números com barra em 2013 a 2016, como `115406/20415`); o padrão do código de fornecedor estrangeiro era descrito como sete dígitos e passa a `EX` mais sete caracteres. O README traz o custo de uma rodada (14 chamadas ao CKAN para listar, cerca de 288 MB na primeira rodada dos cinco datasets novos).
- Nos contratos de colunas dos cinco datasets novos, as colunas de valor monetário (`valor_pagamento`, `valor_contrato`, `valor_estimado`, `valor_total`) e a lógica `formacao_professores` passam a ter tolerância zero (`max_invalid_frac = 0`): uma linha com valor inválido (por exemplo `Talvez` em 2.000 linhas de `SIM`/`NÃO`) derruba a conversão do arquivo, com a coluna e o valor na mensagem, em vez de virar nulo calado dentro da tolerância padrão de 0,1% do motor. O valor vazio e as sentinelas declaradas seguem nulos.
- A conversão de `bolsistas-uab` recusa o arquivo cuja coluna `SG_PROGRAMA` traz um programa que não é `UAB` (o CSV do ProEB, que a fonte publica no pacote da UAB, tem os mesmos cabeçalhos e entraria como dado da UAB); `bolsistas-proeb` recusa o que traz `UAB`. A mensagem do erro diz o programa encontrado. As colunas que todos os layouts reais de cada um dos cinco datasets novos trazem passam a ser `obrigatoria` no contrato de colunas: um arquivo sem uma delas falha com os nomes que faltam, em vez de gravar um Parquet com essas colunas em branco. As colunas que só alguns layouts trazem (a moeda dos contratos de 2021 e 2022, as de 2024 em diante dos bolsistas) continuam podendo faltar.
- A origem do `bolsistas-proeb` reaproveita o pacote que a busca do tema de `bolsistas-uab` já trouxe, em vez de pedir o `package_show` a mais a cada rodada (uma chamada a menos numa fonte lenta; pedido sozinho, o `bolsistas-proeb` ainda faz o `package_show`). E o filtro por arquivo (o ProEB, ou o que `FORA_DO_CONJUNTO` tira) passa a vir antes de o core agrupar os recursos pelo `name`: se a fonte publicar o arquivo do ProEB e o da UAB 2025 com o mesmo `name`, cada dataset recebe o seu, em vez de um dos dois sumir.
- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial, inclusive na noite sem arquivo novo, em que os outros grupos só foram verificados e estão em dia, também pelo `sync --from-plan`, com ou sem `--force`; 1 só quando nenhum grupo foi verificado, como no grupo pedido sozinho; o resumo JSON diz `partial`), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- Os dados de teste de `tests/test_lake.py` e `tests/test_lake_tipado.py` (teses) deixam de ter nomes de pessoa e identificadores com cara de reais: autores e orientadores passam a `PESSOA FICTICIA N`, o número de CPF vira `00000000000`, os documentos mascarados, os códigos de pessoa e de produção e os códigos de programa e de IES viram valores zerados. Só os testes mudam; o código do conversor não.

### Alterado

- Piso do `quantilica-cli` no grupo de desenvolvimento sobe de 0.30.0 para 0.30.1, a primeira versão cujo `sync --from-plan` conta o item `listing-error` do plano como erro; o plugin passa a usar `LISTING_ERROR_REASON` do SDK. Um host com `quantilica-cli` 0.30.0 ainda lista e baixa os outros grupos, mas o `sync --from-plan` não conta o grupo que falhou.
- `discover`: falha ao ler o CKAN (fonte fora do ar, bloqueio, resposta vazia) sai com código 2 e a causa na saída, em vez de um traceback com código 1. Para quem agenda a descoberta, 2 é "não consegui ler", nunca "sem novidades".

### Adicionado

- **Contrato de colunas por dataset** (`src/capes_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `capes_fetcher.lake.contrato()`): nomes descritivos, nome na fonte de todos os layouts (com os sinônimos de cabeçalho que o conversor reconhecia), tipo, sentinelas, descrição e unidade de cada coluna de `teses` (75 colunas), `programas` (33) e `cursos` (28). A tabela Variáveis das páginas em `docs/datasets/` passa a derivar dele.

### Alterado

- A coluna do contrato que o layout do arquivo não traz (por exemplo `resumo_ingles` no layout antigo das teses, `nome_area_basica` e `clientela_quadrienal_2017` nos programas) deixa de ser gravada como coluna nula: fica fora do Parquet e listada em `quantilica.missing_columns` no rodapé (comportamento do `quantilica-analytics` 0.24.0, piso do extra `analysis`). Os Parquets de layouts diferentes passam a ter colunas diferentes; leia com união por nome.
- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). `ano_base` e `ano_inicio_programa` viram `int32`; `quantidade_paginas` vira `int64` (`-1` vira nulo); os indicadores `IN_REDE` (`SIM`/`NÃO`), `IN_ORIENT_PARTICIPOU_BANCA`, `IN_TRABALHO_MESMA_AREA` e `IN_TCC_COM_VINCULO_PRODUCAO` viram lógicos; a data da situação de cursos e programas vira `timestamp` (`data_hora_situacao_curso` e `data_hora_situacao_programa`); `AN_INICIO_PREVISTO = 9999` vira nulo; códigos continuam texto. Em `teses`, `data_matricula` vira `date` e `data_hora_inicio_area_concentracao`, `data_hora_fim_area_concentracao`, `data_hora_inicio_linha_pesquisa` e `data_hora_fim_linha_pesquisa` viram `timestamp`, cada uma lida nos formatos das duas eras (`DD/MM/AAAA HH:MM:SS` e `DDMMMAAAA:HH:MM:SS`); `data_defesa` vira o instante `data_hora_defesa` (`timestamp`), que lê as sete formas da fonte (`DD/MM/AAAA`, `DD/MM/AAAA HH:MM:SS`, `DD/mmm/AA` com ano de dois dígitos e pivô 50, `DDMMMAAAA` e `DDMMMAAAA:HH:MM:SS`), inclusive as 7 linhas com hora real. Exemplos de nomes: `an_base` → `ano_base`, `nm_grau_curso` → `nome_grau_curso`, `sg_uf_programa` → `sigla_uf`, `cd_programa_ies` → `codigo_programa`, `cd_entidade_capes` → `codigo_ies`, `in_rede` → `em_rede`, `autor` → `nome_discente`, `orientador` → `nome_orientador_1`, `documento_discente` → `cpf_discente`, `abstract` → `resumo_ingles`, `data_defesa` → `data_hora_defesa`, `dt_matricula` → `data_matricula`, `dh_inicio_area_conc` → `data_hora_inicio_area_concentracao`, `nr_paginas` → `quantidade_paginas`, `dt_situacao_curso` → `data_hora_situacao_curso`. Um lake gerado por versões anteriores é reconvertido, arquivo a arquivo, na primeira rodada (o Parquet sem contrato não conta como em dia); apague `capes/<dataset>` do lake antes se quiser garantir que não reste Parquet antigo, sem contrato, de um bruto que saiu do acervo.
- **Uma coluna por conceito, qualquer que seja o layout da fonte.** Onde o nome da coluna muda entre as eras, o lake deixa de ter uma coluna por layout: `Regiao` (1987 a 2012) e `NM_REGIAO` (2013 em diante) dão `nome_regiao`; o mesmo para `sigla_uf`, `codigo_grande_area`, `nome_grande_area`, `codigo_area_conhecimento`, `nome_linha_pesquisa`, `descricao_biblioteca_depositaria`, `nome_idioma`, `url_texto_completo`, `volume` (texto), `quantidade_paginas` e `ano_inicio_programa` (programas). Um arquivo com dois cabeçalhos do mesmo conceito falha na conversão, nomeando os dois.
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, com o nome da coluna na mensagem; antes ela era gravada como texto. O mesmo vale para um arquivo com duas colunas sinônimas ao mesmo tempo (por exemplo `CD_ENTIDADE_ENSINO` e `CD_ENTIDADE_CAPES`), que antes mantinha a segunda com o nome normalizado. Um ano-base que não é número também derruba a conversão do arquivo (antes ia para a partição de quarentena); o ano-base vazio continua indo para a quarentena.
- O extra `analysis` passa a depender de um `quantilica-analytics` (e de um `quantilica-core`) com contrato de colunas tipado (`DataContract.from_toml`, `write_polars(contract=)`, `SCHEMA_VERSION`); os pisos de versão são fixados na release.
- A mensagem de erro de conversão de um arquivo passa a ter todas as linhas do erro do motor (antes, só a primeira), para que a coluna que falhou apareça.
- Documentação: `docs/datasets/teses.md` passa a dizer que o bruto tem os 38 arquivos de 1987 a 2024 (a página dizia que faltavam 2017 e 2021) e que o layout C começa em 2017.

## [0.6.4] - 2026-12-16

### Alterado

- Piso do `quantilica-core` sobe de 0.19.0 para 0.26.0 (dependência e grupo de desenvolvimento). O piso anterior não podia ser testado junto com os pisos de `quantilica-analytics` 0.15 e `quantilica-cli` 0.30, que já exigem o core 0.26.0. A suíte passa com as dependências diretas nas menores versões permitidas, em Python 3.12 e 3.14.

## [0.6.3] - 2026-12-16

### Alterado

- Pisos das dependências ajustados para o menor valor com que a suíte passa: `polars>=1.30.0` no extra `analysis` (o conversor do lake usa `scan_csv(infer_schema=...)`, aceito a partir dessa versão; o piso anterior, 1.0.0, não funcionava) e `typer>=0.15.4` no grupo de desenvolvimento (versões anteriores falham com o click 8.1).

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- O token do trimestre no nome do arquivo bruto passa a não ter zero à esquerda (`AAAA-T1`, e não `AAAA-T01`), como a norma do identificador define. Nenhum catálogo usa trimestre hoje, então nenhum arquivo existente muda de nome.

## [0.6.2] - 2026-12-09

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- O conversor do lake decide o dataset pela pasta de primeiro nível do bruto (`teses/`, `programas/` ou `cursos/`), e não mais por um trecho do nome do arquivo ou do membro do ZIP. Antes, nomes como `recursos-...` (casava `curso`) e `...-dos-programas` (casava `programa`) iam para o dataset errado. Só essas três pastas alimentam o lake; um arquivo na raiz ou em outra pasta é ignorado e registrado no log. Todos os membros CSV de um ZIP vão para o dataset da pasta dele. A conversão dos arquivos que o fetcher grava nessas três pastas não muda.

### Adicionado

- Rede: as conexões à CAPES usam IPv4 por padrão. O servidor entrega 12 a 15 MB/s por IPv4 e só 1 a 2 MB/s por IPv6, e o httpx prefere IPv6 (o download dos CSVs de teses não terminava). A variável `CAPES_ADDRESS_FAMILY` aceita `ipv4` (padrão), `ipv6` e `auto` (comportamento anterior); `CapesClient(address_family=...)` vence a variável; valor inválido levanta `ValueError`. Vale para o cliente do CKAN, o de download e o HEAD de frescor.

## [0.6.1] - 2026-11-28

### Adicionado

- Catálogo: dois pacotes que o CKAN passou a publicar, ambos `listed` (catalogados, sem download): `2021-a-2025-servidores-da-capes` (grupo `gestao`, tema `servidores-da-capes`; CSV de 2021 a 2024 com 355 486 bytes e de 2025-2026 com 85 793) e `2023-a-2025-projetos-de-cooperacao-internacional-pesquisa-scba` (grupo `bolsas`, tema novo `projetos-de-cooperacao-internacional-pesquisa`, da área de bolsas e auxílios; CSV de 2023 com 189 575 bytes, de 2024 com 442 044 e de 2025-2026 com 43 883). Cada pacote traz também o XLSX equivalente e os metadados em PDF e HTML. O catálogo passa de 26 para 27 temas.

### Removido

- Catálogo: três pacotes deixaram de ser públicos no CKAN entre 2026-11-03 (snapshot anterior do catálogo) e 2026-11-28 (o `package_list` não os traz mais e o `package_show` responde 403; confirmado em 2026-11-28; não houve renomeação, fusão em outro pacote nem recurso equivalente em outro pacote da fonte): `2021-a-2025-dotacao-e-execucao-orcamentaria-da-capes` (tema Dotação e Execução Orçamentária; sobra a era `2013-a-2020`), `2023-a-2025-bolsas-dos-mestrados-profissionais-em-rede-nacional-proeb` (sobram as eras até 2022) e `2023-a-2025-bolsistas-da-universidade-aberta-do-brasil-uab` (sobram as eras até 2022). Os três eram `listed`: nunca houve arquivo baixado deles, e o fetcher não apaga nada. Se a fonte os republicar, o `discover` os apontará como pacotes novos.

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- Catálogo: `2023-a-2025-programa-universidade-aberta-do-brasil-uab` ganhou um terceiro CSV (e XLSX) na fonte; a contagem passa de 2 para 3.
- Testes: o `package_list` gravado passa a ser o de 2026-11-28 (88 pacotes) e novos testes provam que um grupo só de pacotes listados nunca consulta a fonte e que um pacote que baixa (teses, programas, cursos) e some do CKAN levanta erro em vez de devolver lista vazia.

## [0.6.0] - 2026-11-28

### Adicionado

- `plugin`: declara `expected_empty_groups` com os 8 grupos que só têm pacotes `listed` (`pessoas`, `producao`, `projetos`, `bolsas`, `formacao-professores`, `fomento`, `periodicos`, `gestao`). Eles são catalogados e nunca baixam; com o `quantilica-cli` 0.30.0, que trata catálogo vazio como erro, sair sem entradas nesses grupos não gera aviso nem erro. Os grupos que baixam (`teses`, `programas`, `cursos`) seguem falhando se esvaziarem. Exige `quantilica-cli>=0.30.0` no host.
- `client`: `pick_package_resources` avisa em WARNING quando dois recursos de formato baixável (CSV ou ZIP) e URLs diferentes dividem o mesmo `name` no CKAN: o core fica com um só por nome e o outro deixava de ser coletado sem aviso. A linha traz o pacote, o nome e as duas URLs. A escolha não mudou. O XLSX que duplica o CSV é a deduplicação esperada e não gera aviso.

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- `client`: `CapesClient.download_resource` chamava `download_with_manifest` com `manifest_path=` e sem `source_id`, `dataset_id` e `producer` (`TypeError` em qualquer chamada real; o teste mockava o método do core). Agora recebe `dataset_id` (obrigatório), `source_id="capes"`, `producer="capes-fetcher"`, `force` e `expected_format` (por padrão, o da extensão do destino, de modo que HTML de bloqueio com HTTP 200 não vira arquivo), e devolve o `Path` baixado, como o core, em vez de um manifesto. Testada com o `download_with_manifest` real sobre transporte simulado. Nada no monorepo a chamava.
- `client`: o cliente da descoberta (`package_list`, `package_show`) deixa de ser um `HttpClient` próprio e passa a ser o cliente padrão do host, que respeita `QUANTILICA_HTTP_*`, `QUANTILICA_SSL_VERIFY` e o bundle de CA. O tempo por requisição fica em no mínimo 300 s (o servidor é lento), salvo `QUANTILICA_HTTP_TIMEOUT`. Sem o host instalado, cai num cliente do core com a verificação TLS lida do ambiente.
- `plugin`: o HEAD de frescor do `check` usa o cliente padrão do host, com o orçamento curto de antes (30 s, 2 tentativas). O orçamento é definido antes de abrir o cliente (`with`): o `__enter__` monta o cliente httpx com o timeout que o objeto tem naquele instante, e mudá-lo depois não o alcançava (a sonda ficava com os 180 s do cliente padrão). O teste confere o timeout efetivo do httpx dentro do `with`.

### Alterado

- Dependência de desenvolvimento: `quantilica-cli>=0.30.0`.

## [0.5.2] - 2026-11-24

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- `lake`: o conversor passa a ter `inventory()`, e a auditoria do lake deixa de acusar `sem_parquet` no CSV que o conversor ignora de propósito por ter conteúdo idêntico ao de outro. O `convert` grava o primeiro arquivo, na ordem dos arquivos vigentes, e conta `skipped` o seguinte, mas a cobertura da auditoria o cobrava. Dentro do mesmo dataset (pelo nome), o arquivo vigente de sha256 igual ao de um que vem antes é declarado `gemeo` (o hash só é calculado entre arquivos do mesmo tamanho). Arquivo que não é ZIP nem CSV é `nao_tabular`; versão antiga de um bruto que tem outra mais nova é `superado` e não entra na comparação; os demais seguem esperando Parquet. O `convert` não muda.
- Correção de uma afirmação da 0.4.0: a CAPES não publica o mesmo arquivo de `cursos` em dois anos. Os quatro recursos do pacote 2013 a 2016 têm cada um o próprio ano-base (2013, 2014, 2015 e 2016). O que se via em `cursos_2013` e `cursos_2015` vinha de coletas anteriores à 0.3.0, que liam o primeiro ano do nome do recurso (2013) e davam o mesmo nome aos quatro arquivos; desde a 0.3.0 cada um tem o seu caminho (`cursos_2013` a `cursos_2016`), agora coberto por teste com os nomes reais dos recursos. Onde a 0.4.0 diz que os anos 2013, 2014 e 2016 de `cursos` "continuam sem dados" por falta de arquivos na fonte, leia: faltavam apenas os arquivos corretos na coleta; a fonte os publica. A documentação de `cursos` foi corrigida no mesmo sentido.

## [0.5.1] - 2026-11-19

### Adicionado

- Testes: identidade do registro conferida.

### Alterado

- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).
- `lake`: o build sem mudança não lê mais o bruto. Antes de abrir o ZIP, transcodificar o CSV, varrer as colunas ou calcular o hash do CSV, confere pelos rodapés do lake (`LakeWriter.origin_complete`, que usa o sha256 do sidecar) se o bruto já está em dia e com todas as saídas e, estando, só conta `skipped` pelas saídas declaradas (`origin_outputs`). Cada Parquet declara as saídas do bruto no dataset (a união dos anos de todos os membros): conversão interrompida deixa de virar pulo permanente e lake gravado antes da declaração reconverte uma vez. Membro com erro ou duplicata continua sendo reportado a cada build. O filtro pelo nome vale só para o CSV solto; o ZIP segue roteado pelo rótulo do membro (o nome do ZIP só desempata), e o ZIP que não está completo no dataset tem apenas o diretório central listado, sem extrair nem varrer. A conferência de colisão de partições com outro arquivo segue valendo: o bruto em dia só é aberto se um segundo arquivo cair nas mesmas partições. Mesma contagem de `converted`/`skipped`/`errors`; `force` e bruto novo seguem convertendo. Exige `quantilica-analytics>=0.15.0`.
- `lake`: um bruto em dia cujos anos já foram reivindicados por outro bruto que vem antes na ordem deixa de ser pulado sem conferência; segue o caminho normal e a colisão (erro de conteúdo diferente ou duplicata) é conferida a cada build, como sem o pulo.
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.5.0] - 2026-11-10

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).- Os CSVs de teses de 2017 e 2021 (~450 MB cada) falhavam no download com "Operation failed after 8 attempt(s)" (`ReadTimeout` e "peer closed connection"). O servidor da CAPES é lento e instável: às vezes só envia os cabeçalhos depois de minutos (o proxy devolve 504 aos ~300 s, e o timeout de 180 s do cliente estourava antes), entrega esses arquivos a dezenas ou poucas centenas de KB/s e não aceita `Range`, então toda falha recomeça do zero. O timeout de leitura (tempo sem receber bytes) passa de 180 s para 600 s e não há limite total para o download; as tentativas caem de 8 para 6, com espera inicial de 30 s entre elas, para que uma sequência de falhas lentas caiba no prazo da execução agendada. O download também pede o corpo sem compressão (`Accept-Encoding: identity`): com gzip o servidor ora omitia o tamanho do arquivo, o que impedia conferi-lo. Os valores continuam sobrescrevíveis por `QUANTILICA_HTTP_TIMEOUT`, `QUANTILICA_HTTP_ATTEMPTS` e `QUANTILICA_HTTP_RETRY_DELAY`.

## [0.4.0] - 2026-11-09

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).- `lake`: em `teses`, `resumo` passa a ser sempre o resumo em português (`DS_RESUMO`) e a nova coluna `abstract` traz o abstract em inglês (`DS_ABSTRACT`). Antes as duas colunas de origem apontavam para `resumo`: nos arquivos de 2013 em diante `resumo` recebia o abstract em inglês e o resumo em português ficava em `ds_resumo`. No layout antigo (1987 a 2012) `resumo` continua vindo de `ResumoTese` e não há `abstract`. **Mudança de contrato:** `abstract` é uma coluna nova, o conteúdo de `resumo` muda de idioma (inglês para português) nos anos de 2013 em diante e `ds_resumo` deixa de existir. **Reconverta `teses`** (veja "Como reconverter" abaixo).
- `lake`: `cursos` e `programas` passam a particionar por `ano` pelo valor da coluna de ano-base (`AN_BASE`), e não pelo ano do nome do arquivo. Antes, `cursos_2013` e `cursos_2015`, que trazem o mesmo conteúdo com `AN_BASE` = 2015, geravam `ano=2013` e `ano=2015` com as mesmas linhas. Quando o nome e a coluna divergem, vale a coluna e a conversão registra um aviso. Quando dois arquivos cobrem exatamente o mesmo conjunto de anos (o arquivo inteiro com o nome errado), o de conteúdo idêntico é ignorado com aviso e o de conteúdo diferente gera erro explícito, sem misturar dados. Anos que apenas se cruzam e a partição de quarentena (ano nulo) não são colisão: cada arquivo grava com a própria chave. **Reconverta `cursos` e `programas`** (veja "Como reconverter" abaixo). Os anos 2013, 2014 e 2016 de `cursos` continuam sem dados: o arquivo publicado com nome 2013 traz o ano-base 2015 e não há arquivos para 2014 e 2016.
- **Como reconverter** (`teses`, `cursos` e `programas`): apague `capes/cursos`, `capes/programas` e `capes/teses` do lake e converta de novo; `--force` não basta. A conversão só remove arquivos antigos da mesma chave, então o parquet anterior ficaria ao lado do novo (por exemplo, `cursos` de 2015 com 12.120 linhas em vez de 6.060, e `ano=2013` ainda com dados de 2015). Atenção: a detecção de colisão entre arquivos vale dentro de uma única execução de `convert()`; uma execução incremental não a detecta contra arquivos já convertidos.

### Adicionado
- Documentação dos dados em `docs/`, conforme a norma de documentação dos dados: página, dicionário de todas as variáveis e esquema de referência para cada um dos três datasets (`teses`, `programas` e `cursos`). Um teste a verifica.

## [0.3.0] - 2026-11-05

### Adicionado
- `check` faz um HEAD curto (2 tentativas, 30 s) por recurso, em vez de 5 tentativas com espera longa; o tempo total cai de ~18 min para menos de 1 min. Se o HEAD falhar, o item usa tamanho e data do CKAN, com caminho estável e ação `download`.
- Downloads com mais tentativas (8) e espera maior entre elas (10 s) diante de 503 do servidor; os padrões continuam sobrescrevíveis por `QUANTILICA_HTTP_ATTEMPTS` e `QUANTILICA_HTTP_RETRY_DELAY`.
- `sync` baixa com 2 downloads paralelos por padrão (antes 4); `--workers` continua valendo.

### Alterado
- A saída do CLI passa a usar o console Rich em vez de `typer.echo`.
- O carimbo do nome do arquivo bruto é a data do `Last-Modified` do arquivo; sem ela, a data do CKAN (`remote_modified`, que viaja no plano); só então a de hoje. Falha no HEAD não produz mais arquivo `@<hoje>`.

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).- Recursos multianuais (`programas` e `cursos` de 2013 a 2016) tinham o ano lido da era (2013) e colidiam no mesmo identificador e caminho, com quatro conteúdos diferentes no mesmo arquivo. O ano passa a vir do sufixo `_AAAA` do recurso (`*_2013` a `*_2016`); colisões residuais ganham sufixo estável (pacote e id curto do recurso). Identificadores sem colisão não mudam.

## [0.2.1] - 2026-11-04

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).- `lake`: CSV em cp1252 com bytes indefinidos (0x8d, 0x90...) converte em vez de falhar com `'charmap' codec can't decode`; o tratador de erros não reconhecia o encoding que o Python reporta (`charmap`). Os bytes viram o controle C1 de mesmo código, sem perda de linha.

## [0.2.0] - 2026-11-04

### Adicionado
- Catálogo completo por domínio (`catalog_<dominio>.py`, 11 grupos): os 89 pacotes do CKAN (2026-11-03), fatias por era dos 26 temas do portal, com `tier` (`r1` baixa hoje; `listed` = listado, download em release futura). R1 segue com 10 pacotes (teses 4, programas 3, cursos 3); os 79 restantes ficam listados. XLSX (duplicam os CSV), RDF e TTL nunca são baixados.
- `MACRO_ALIASES` (`pos-graduacao`, `bolsas-e-fomento`, `institucional`); `GROUP_ALIASES` agora mapeia para listas.
- `quantilica capes catalogo [grupo] [--tier]` (sem rede) e `quantilica capes discover [--json] [--fail-on-change]` (`capes_fetcher.discover.discover()`): pacotes novos (era nova de um tema) e removidos na fonte; resposta vazia vira erro, nunca "tudo removido".
- `CapesClient.package_names()` (`package_list`).
- O catálogo web de teses (`catalogodeteses.capes.gov.br`, POST, 20 por página) segue fora do fetcher: não serve para coleta em massa.
- Limitação: o servidor é muito lento (`package_list` ~130 s e `package_search` com 100 pacotes ~250 s em 2026-11-03); o `discover` consulta só `package_list`.

### Corrigido

- Falha de um grupo descoberto pelo tema ou apontado para um recurso (`bolsistas-uab`, `ofertas-uab`, `contratos`, `licitacoes`, `bolsistas-proeb`) não impede mais a listagem e o download dos outros grupos. Antes, um 503 no `package_search` de um tema, um tema vazio, um 503 no `package_show` da origem do ProEB ou o arquivo do ProEB renomeado derrubavam o `sync` e o `check` sem grupo antes de listar `teses`, `programas` e `cursos`. Agora o grupo que falhou fica sem entradas, a causa vai ao log e ao resumo (erro `descoberta:<grupo>`), o `sync` sai 3 (coleta parcial; 1 se nada foi coletado ou se o grupo pedido sozinho falhou), o `sync --dry-run` também sai 3 e o `check` grava no plano um item `skip-unavailable` com motivo `listing-error`. `catalog.list_datasets` ganha o parâmetro `falhas` (sem ele, a falha sobe como exceção, como antes); o `discover` continua falhando alto (saída 2).- Política de frescor volta a F2 (`HEAD_FALLBACK_GET`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.
- Aliases de grupo (`sync padrao` etc.): o `FetcherApp` recebia `alias -> str` e o
  SDK fazia `list("teses")`, resolvendo para `['t', 'e', 's', ...]` ("Grupo
  desconhecido: 't'"). O plugin agora passa `alias -> [grupo]`.
- `lake`: a partição `ano` agora é por linha (`ano_base`), não mais o ano da
  primeira linha do arquivo; CSV multi-ano gera uma partição por ano. Linha sem
  ano válido vai para `ano=__HIVE_DEFAULT_PARTITION__` com aviso de contagem
  (antes recebia 2024 em silêncio); sem `ano_base`, só um ano único declarado no
  nome do arquivo é aceito, senão o arquivo vira erro.
- `lake`: cada membro de ZIP é uma origem própria (`composite_file_key`);
  leitura em streaming (transcodificação em blocos para UTF-8/cp1252 explícito +
  `scan_csv` lazy), sem `read_bytes`/`StringIO`; colunas lidas como texto.
- `lake`: cabeçalhos com `CD_ENTIDADE_ENSINO` e `CD_ENTIDADE_CAPES` juntos
  quebravam (`codigo_ies` duplicada); só uma recebe o nome canônico e a outra
  mantém o nome normalizado.
- `tests/test_plugin.py::test_cli_list` não acessa mais a rede (catálogo
  mockado); testes de rede usam `@pytest.mark.network` e ficam fora do
  `pytest -q` padrão.
- `sync` passa a baixar os CSVs reais: o catálogo gerava ids inexistentes
  (`teses_2021`) e baixaria o JSON do pacote. Agora descobre os pacotes no CKAN
  e expande um recurso por ano.
- `CAPES_CKAN_URL` aponta para a raiz do portal (o `CkanClient` já acrescenta
  `/api/3`).
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install capes --extra analysis`), sem traceback.

## [0.1.0] - 2026-11-01

### Adicionado
- Versão inicial do pacote `capes-fetcher` (`quantilica capes`).
- Suporte a `list`, `check`, `sync` e verificação de frescor via SDK `FetcherApp`.

- Conversor Universal Hive Parquet Lake com `DatasetSpec` em `lake.py`.

