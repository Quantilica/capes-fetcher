# CAPES — pós-graduação (`capes`)

O `capes-fetcher` coleta dados abertos da Coordenação de Aperfeiçoamento de Pessoal de Nível Superior (CAPES), fundação do Ministério da Educação, a partir do portal de dados abertos da instituição (CKAN). Converte para o lake em Parquet particionado conjuntos sobre a pós-graduação stricto sensu brasileira, extraídos da Plataforma Sucupira (o catálogo de teses e dissertações, os programas e os cursos), e sobre a gestão da própria CAPES, o programa Universidade Aberta do Brasil (bolsistas e ofertas de cursos da UAB) e os mestrados profissionais em rede do ProEB (bolsistas).

| Dataset | O que é | Origem | Período | Página |
|---|---|---|---|---|
| `teses` | Catálogo de Teses e Dissertações: uma linha por trabalho de conclusão defendido em programa de pós-graduação | Pacotes "Catálogo de Teses e Dissertações - Brasil" do portal de dados abertos | 1987 a 2024 | [teses](datasets/teses.md) |
| `programas` | Programas de pós-graduação stricto sensu por ano-base: instituição, área, conceito, situação | Pacotes "Programas da Pós-Graduação Stricto Sensu" | 2013 a 2024 | [programas](datasets/programas.md) |
| `cursos` | Cursos (mestrado, doutorado e variantes profissionais) dos programas, por ano-base | Pacotes "Cursos da Pós-Graduação Stricto Sensu" | 2013 a 2024 (veja os cuidados de uso) | [cursos](datasets/cursos.md) |
| `bolsistas-uab` | Pagamentos de bolsas aos bolsistas da Universidade Aberta do Brasil (UAB), por mês de referência | Pacotes "Bolsistas da Universidade Aberta do Brasil (UAB)" | 2013 a 2024 (sem 2025: veja a página) | [bolsistas-uab](datasets/bolsistas-uab.md) |
| `bolsistas-proeb` | Pagamentos de bolsas aos bolsistas dos mestrados profissionais em rede nacional (ProEB), por mês de referência | Um CSV (ano-base 2025) que a fonte publica dentro do pacote de bolsistas da UAB | 2025 (só um ano: veja a página) | [bolsistas-proeb](datasets/bolsistas-proeb.md) |
| `ofertas-uab` | Ofertas de cursos de educação a distância do Programa UAB por instituição, curso e polo, com a contagem de alunos por situação | Pacotes "Programa Universidade Aberta do Brasil (UAB)" | 2013 a 2025 (por ano de início da oferta) | [ofertas-uab](datasets/ofertas-uab.md) |
| `contratos` | Contratos administrativos da CAPES com empresas (e termos aditivos, em 2013 a 2016): empresa, número, vigência e valor máximo | Pacotes "Contratos realizados pela CAPES" | 2010 a 2025 (por ano de registro do contrato) | [contratos](datasets/contratos.md) |
| `licitacoes` | Licitações, dispensas e inexigibilidades da CAPES: data de publicação, modalidade, identificador no PNCP e valores estimado e homologado | Pacote "Licitações da CAPES" | 2023 a 2025 | [licitacoes](datasets/licitacoes.md) |

## Como a CAPES publica

- O portal `dadosabertos.capes.gov.br` organiza os dados em pacotes por tema e por intervalo de anos (por exemplo, "[2021 a 2024] Catálogo de Teses e Dissertações - Brasil"). Cada pacote traz um CSV e um XLSX por ano-base, mais um PDF e uma página de metadados no catálogo `metadados.capes.gov.br`.
- Os três conjuntos têm periodicidade anual, segundo o portal; o documento de metadados diz que a atualização ocorre, em geral, no primeiro semestre de cada ano, e que pode haver reenvio de anos anteriores quando o calendário de coleta é reaberto.
- Licença declarada em todos os pacotes: Creative Commons Attribution (CC BY), http://www.opendefinition.org/licenses/cc-by.
- Os dados vêm da coleta feita pelos programas na Plataforma Sucupira. Segundo a CAPES, só a última imagem homologada de cada programa vale para a avaliação, e programas podem retificar informações depois do envio.
- Os CSVs são separados por `;` e, nos arquivos conferidos, não estão em UTF-8; o conversor os lê em Windows-1252.

O fetcher guarda cada versão baixada com a data de coleta no nome do arquivo (`<arquivo>@AAAAMMDD`); o lake converte a versão mais recente de cada arquivo.

## Como os conjuntos se relacionam

- `programas`, `cursos` e `teses` compartilham o código do programa: `codigo_programa` é o mesmo nos três (texto de 13 caracteres, cujos 8 primeiros dígitos correspondem ao código da instituição na CAPES, `codigo_ies`, segundo a documentação da CAPES). Numa amostra de 2024, os 126 programas presentes em `teses` constam todos em `programas`, e os 4.635 programas de `cursos` constam todos em `programas`.
- Um programa tem um ou mais cursos (mestrado, doutorado); uma tese ou dissertação pertence a um programa.
- `bolsistas-uab` (pagamentos de bolsas) e `ofertas-uab` (ofertas de cursos e contagem de alunos) são do mesmo programa e de temas diferentes do portal, e não compartilham código entre si. `bolsistas-proeb` é de outro programa (os mestrados profissionais em rede), com a mesma estrutura de pagamentos de `bolsistas-uab`, e vem de um arquivo que a fonte publica dentro do pacote da UAB.
- Os pacotes da CAPES cobrem outros temas (bolsas, produção intelectual, docentes, periódicos, entre outros) que o fetcher cataloga, mas ainda não baixa nem converte.

## Quebras que valem para mais de um conjunto

| Desde | Mudança | Afeta |
|---|---|---|
| 2013 | Os dados passam a vir da Plataforma Sucupira; o layout dos arquivos muda (nomes de coluna em `AN_BASE`, `CD_PROGRAMA` etc.) | `teses`, `programas`, `cursos` |
| 2017 | Os programas ganham a coluna `NM_AREA_BASICA` e perdem a coluna de clientela da Avaliação Quadrienal 2017; `ANO_INICIO_PROGRAMA` passa a `AN_INICIO_PROGRAMA` | `programas` |

Os nomes de coluna e os formatos de data variam entre esses grupos de anos. No lake, as colunas têm nomes descritivos em português e tipos (inteiros, lógicos e texto) definidos pelo contrato de colunas do fetcher; cada conceito é uma só coluna em todos os layouts, a coluna que só existe em alguns layouts não é gravada nos demais (fica em `quantilica.missing_columns`; lida com união por nome, vem nula), as datas viram `date` ou `timestamp` (o contrato lista um formato por era na mesma coluna). O dicionário de cada coluna (nome na fonte, tipo, descrição e unidade) está na tabela Variáveis de cada página.
