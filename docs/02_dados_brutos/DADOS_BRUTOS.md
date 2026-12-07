# Etapa 2 — Dados brutos

> Descreve **de onde vêm os dados**, **como estão organizados** em `dados_brutos/` e **o que foi conferido** neles antes de qualquer limpeza.
> Os arquivos de `dados_brutos/` são os originais e **não são editados**. Toda transformação acontece nas etapas seguintes.
> Os anos baixados seguem a classificação da etapa 1 (`docs/01_classificacao/CLASSIFICACAO.md`).

---

## 1. Fontes

| Dado | Fonte | Detalhes |
|---|---|---|
| Dados meteorológicos horários | INMET, estações automáticas, dados históricos | `dados_brutos/FONTES.md` |
| Índices do ENOS (RONI e ONI) | NOAA, Climate Prediction Center | `dados_brutos/FONTES.md` |

### Como os dados do INMET foram obtidos

1. No portal <https://portal.inmet.gov.br/dadoshistoricos>, baixar o arquivo `.zip` de cada ano: 2010, 2011, 2013, 2014, 2015, 2016, 2018, 2019 e 2026.
2. Do `.zip`, copiar **apenas os arquivos da Região Sul** (nome começando por `INMET_S_`, que abrange PR, SC e RS) para a pasta do evento correspondente, **sem renomear nem editar**.
3. **Datas de referência do download:**
   - **17/11/2026** para os arquivos de 2013, 2014, 2015, 2016, 2018 e 2019. Alguns arquivos foram baixados antes dessa data, mas o portal não havia publicado atualizações até lá.
   - **02/12/2026** para os arquivos de **2010 e 2011** (La Niña, incluída depois; etapa 1, seção 6.6), baixados pela equipe.
   - **05/12/2026** para os arquivos de **2026**. Eles substituíram a versão baixada em 17/11/2026, que ia só até 31/10/2026 (ver "Atualização de 05/12/2026", abaixo).
4. Os arquivos de 2026 vão até **30/11/2026**, o último mês publicado pelo INMET na data do download.

### Atualização de 05/12/2026

Em 05/12/2026, a equipe baixou de novo o `.zip` de 2026 e substituiu os 147 arquivos de `dados_brutos/2026/`. Os novos vão até **30/11/2026** (antes, 31/10/2026; o nome passou a terminar em `_A_30-11-2026.CSV`). São as mesmas 147 estações, e as 8 linhas de metadados e o cabeçalho de cada arquivo ficaram idênticos. A versão anterior está no histórico do git (commit `49d0e08`).

Comparando, hora a hora, as duas versões até 31/10/2026, o INMET **revisou dados de 18 estações**: A818, A819, A826, A829, A842, A853, A856, A871, A889, A894, B815, B825, B839, B846, B849, B853, B857 e B859. Todas as mudanças estão entre **julho e outubro de 2026**; nenhuma linha de janeiro a junho mudou. Toda célula alterada passou de valor para vazio ou de vazio para valor: nenhum valor foi trocado por outro, em nenhuma coluna. Nas 5 variáveis do estudo, mudaram **9 245 células de 14 estações** (707 em julho, 1 161 em agosto, 3 062 em setembro e 4 315 em outubro). Nas outras 4 (A829, A894, B857 e B859), só mudaram colunas que o estudo não usa.

| Variável | Valor → vazio | Vazio → valor |
|---|---|---|
| Precipitação | 5 442 | 128 |
| Pressão | 1 496 | 448 |
| Temp. máx. | 679 | 130 |
| Temp. mín. | 645 | 129 |
| Umidade | 20 | 128 |
| **Total** | **8 282** | **963** |

Nas contagens das seções 5.2 a 5.4, a revisão mudou um único caso: Taquari (B815) caiu de 99,4 % para 36,0 % das horas de setembro de 2026 com temperatura máxima válida, e setembro passou de 101 para 100 estações cobertas (seção 5.3). As demais mudanças dessas seções vêm da inclusão de novembro. As médias da seção 5.1 refletem as duas coisas.

## 2. Organização

```
dados_brutos/
├── FONTES.md            fontes, datas de acesso e formato de cada dado
├── la_nina/             La Niña 2010/11 (evento de contraste)
│   ├── 2010/            76 arquivos
│   └── 2011/            78 arquivos
├── neutro/              evento neutro 2013/14
│   ├── 2013/            81 arquivos
│   └── 2014/            82 arquivos
├── fraco/               El Niño fraco 2018/19
│   ├── 2018/            91 arquivos
│   └── 2019/            94 arquivos
├── forte/               El Niño forte 2015/16
│   ├── 2015/            82 arquivos
│   └── 2016/            90 arquivos
├── 2026/                evento em estudo 2026/27 (até 30/11/2026): 147 arquivos
└── indices_enos/
    ├── RONI.ascii.txt   índice oficial da NOAA (rótulo dos eventos)
    └── ONI.ascii.txt    índice tradicional (comparação)
```

- Cada evento ocupa **dois anos-calendário**, porque a janela analisada vai de **junho de um ano a maio do seguinte**. Em 2026/27, por enquanto, só há a pasta de 2026.
- Ao todo são **821 arquivos de 150 estações** (PR, SC e RS), um arquivo por estação e por ano. Antes da inclusão da La Niña eram 667; as 78 estações da La Niña já existiam nos outros eventos, então o número de estações não mudou.
- O nome de cada arquivo identifica a estação e o período. Por exemplo, `INMET_S_PR_A807_CURITIBA_01-01-2015_A_31-12-2015.CSV` = região Sul, estado PR, código A807, Curitiba, de 01/01/2015 a 31/12/2015.

## 3. Formato dos arquivos do INMET

| Item | Valor |
|---|---|
| Separador | `;` |
| Decimal | vírgula (`909,5`) |
| Codificação | latin-1 (ISO-8859-1) |
| Linhas 1 a 8 | metadados da estação: região, UF, nome, código, latitude, longitude, altitude e data de fundação |
| Linha 9 | cabeçalho com 19 colunas |
| Linhas seguintes | **uma linha por hora** (UTC) |

### Diferenças de formato entre os anos

| Item | 2010 a 2018 | 2019 em diante |
|---|---|---|
| Coluna de data | `DATA (YYYY-MM-DD)`, ex.: `2013-01-01` | `Data`, ex.: `2019/01/01` |
| Coluna de hora | `HORA (UTC)`, ex.: `00:00` | `Hora UTC`, ex.: `0000 UTC` |
| Valor ausente | `-9999` | célula vazia (nenhum arquivo de 2019 ou 2026 usa `-9999`) |

A etapa de limpeza precisa tratar esses dois formatos. Os arquivos de 2010 e 2011 seguem exatamente o formato de 2013 a 2018: mesmos rótulos nos metadados, mesmos nomes de colunas na mesma ordem, data `AAAA-MM-DD`, hora `HH:MM` e ausente como `-9999` (nas 5 variáveis do estudo, nenhuma célula vazia nem texto no lugar de número).

### Variáveis usadas no estudo

| Variável | Coluna do INMET | Unidade |
|---|---|---|
| Precipitação | PRECIPITAÇÃO TOTAL, HORÁRIO | mm |
| Pressão atmosférica | PRESSAO ATMOSFERICA AO NIVEL DA ESTACAO, HORARIA | hPa (mB) |
| Temperatura máxima | TEMPERATURA MÁXIMA NA HORA ANT. (AUT) | °C |
| Temperatura mínima | TEMPERATURA MÍNIMA NA HORA ANT. (AUT) | °C |
| Umidade relativa | UMIDADE RELATIVA DO AR, HORARIA | % |

A pressão é a do nível da estação, e não a reduzida ao nível do mar. Como o estudo usa anomalias (cada estação comparada com a sua própria média; etapa 4), a diferença de altitude entre as estações não entra na comparação. A justificativa da escolha destas cinco variáveis, e da exclusão das demais colunas do INMET (radiação, vento e ponto de orvalho), ainda será registrada pela equipe.

## 4. Conferência dos arquivos

Antes de qualquer limpeza, cada arquivo foi conferido por um script em Python (pandas), **somente com leitura**, sem alterar nada. Esse script de conferência ficou fora do repositório; as verificações estão descritas abaixo e podem ser refeitas a partir dos arquivos brutos.

### O que foi verificado em cada arquivo

1. O nome segue o padrão do INMET (região, UF, código, estação e período).
2. A UF e o código do nome são iguais aos do cabeçalho de metadados.
3. As datas dentro do arquivo vão exatamente do início ao fim do período indicado no nome.
4. Há uma linha para cada hora do período (número de linhas = dias × 24).
5. Não há horas repetidas nem datas inválidas.
6. O arquivo tem as 19 colunas esperadas.
7. O ano do arquivo pertence ao evento da pasta em que ele está.
8. Não há estação repetida dentro da mesma pasta de ano, e todos os arquivos são da Região Sul.

### Resultado

**Nenhum problema de estrutura nos 821 arquivos.** Todos passaram nas 8 verificações. Os 154 arquivos da La Niña foram conferidos depois, em 02/12/2026, com as mesmas verificações e mais a comparação do cabeçalho com o dos arquivos de 2013. Os 147 arquivos de 2026 baixados em 05/12/2026 foram conferidos de novo, com as mesmas 8 verificações, e também passaram; todos terminam em 30/11/2026.

Algumas estações começam no meio do ano porque foram instaladas ou religadas depois de janeiro. Nesses casos, o período do nome já indica o início real, e as datas internas batem com ele.

| Pasta | Arquivos que não começam em 01/01 |
|---|---|
| la_nina/2010 | 2 (Dom Pedrito, início em 23/04/2010; Itajaí, início em 24/06/2010) |
| la_nina/2011 | 2 (Ventania, início em 15/04/2011; São Mateus do Sul, início em 17/04/2011) |
| neutro/2013 | 1 (início em 29/11/2013) |
| neutro/2014 | 1 (início em 06/11/2014) |
| forte/2015 | 0 |
| forte/2016 | 8 |
| fraco/2018 | 1 |
| fraco/2019 | 3 |
| 2026 | 18 (inícios entre 21/01 e 30/04/2026) |

## 5. Disponibilidade dos dados

Estrutura correta não significa dados completos: uma estação pode ter todas as linhas, mas com os valores ausentes.

### 5.1 Disponibilidade média das 5 variáveis

Percentual de horas com valor válido em relação ao período de cada arquivo (em 2026, até 30/11), em média entre os arquivos da pasta:

| Pasta / ano | Precipitação | Pressão | Temp. máx. | Temp. mín. | Umidade |
|---|---|---|---|---|---|
| la_nina / 2010 | 93,1 | 93,6 | 93,6 | 93,6 | 92,1 |
| la_nina / 2011 | 92,7 | 95,3 | 95,1 | 95,1 | 94,5 |
| neutro / 2013 | 93,8 | 96,2 | 95,9 | 95,9 | 95,0 |
| neutro / 2014 | 87,2 | 93,6 | 93,4 | 93,4 | 93,0 |
| fraco / 2018 | 90,6 | 93,2 | 93,1 | 93,1 | 89,0 |
| fraco / 2019 | 92,0 | 93,7 | 93,6 | 93,6 | 89,3 |
| forte / 2015 | 83,0 | 90,8 | 90,7 | 90,7 | 89,5 |
| forte / 2016 | 88,0 | 92,2 | 92,0 | 92,0 | 91,2 |
| 2026 | **63,6** | **69,0** | **67,7** | **68,4** | **66,4** |

### 5.2 Arquivos praticamente vazios

Arquivos com temperatura máxima válida em menos de 10 % das horas:

| Pasta | Estações |
|---|---|
| 2026 | **12**: Icaraíma, Foz do Iguaçu e Inácio Martins (PR); Tavares – Farol de Mostardas e Cambará do Sul (RS); Novo Horizonte, Indaial, Joaçaba, São Miguel do Oeste, Xanxerê, Caçador e Chapecó (SC) |
| forte/2015 | 1: Santana do Livramento (RS) |
| fraco/2018 | 1: Ilha do Mel (PR) |
| neutro/2014 | 1: Santana do Livramento (RS) |

A maior parte das estações vazias de 2026 está em **SC** (7 das 12). Inácio Martins fica perto do limite (9,54 % das horas). Na La Niña (2010 e 2011), nenhum arquivo está vazio.

Com os arquivos até 31/10/2026, eram 17 estações. Seis saíram da lista só porque têm novembro de 2026 completo: Florianópolis, Urussanga, São Joaquim e Bom Jardim da Serra – Morro da Igreja (SC), Nova Fátima e Paranapoema (PR). De junho a outubro, essas seis continuam com temperatura máxima válida em só 2,8 % a 16,3 % das horas. Inácio Martins entrou na lista porque não tem nenhuma hora válida em novembro (antes, 10,49 %).

O critério usa só a temperatura máxima. Em 10 das 12 estações de 2026, as outras variáveis também ficam abaixo de 10 % das horas. As exceções são Chapecó, que tem chuva e pressão válidas em 99,2 % das horas e temperatura mínima em 44,9 %, e Joaçaba, com chuva, pressão e umidade em 15,0 %. Como a base exige as 5 variáveis válidas (etapa 4), isso não muda o resultado.

### 5.3 Cobertura mês a mês na janela de cada evento

Número de estações com pelo menos 80 % das horas com temperatura máxima válida no mês (meses pelo horário UTC dos arquivos):

| Evento | jun | jul | ago | set | out | nov | dez | jan | fev | mar | abr | mai |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| La Niña (2010/11) | 66 | 67 | 66 | 65 | 72 | 71 | 74 | 71 | 70 | 70 | 70 | 73 |
| neutro (2013/14) | 75 | 72 | 73 | 75 | 78 | 79 | 76 | 76 | 75 | 74 | 77 | 71 |
| fraco (2018/19) | 85 | 82 | 81 | 80 | 78 | 82 | 87 | 86 | 82 | 83 | 80 | 85 |
| forte (2015/16) | 72 | 66 | 71 | 71 | 76 | 73 | 74 | 73 | 71 | 73 | 70 | 65 |
| 2026/27 | 93 | **77** | 99 | 100 | 101 | 109 | — | — | — | — | — | — |

"—" indica mês ainda sem dados publicados. O mês tem todas as suas horas no denominador, mesmo quando o arquivo começa depois do dia 1.

**Falha geral em julho de 2026:** só 77 das 147 estações têm o mês coberto, contra 93 em junho e 99 em agosto. Em julho de 2026, 22 estações não têm nenhuma hora com temperatura máxima válida, 27 têm até 50 % das horas e 21 têm entre 50 % e 80 %. A atualização de 05/12/2026 não mudou esses números.

### 5.4 Estações com junho a novembro completos

Junho a novembro são os únicos meses que 2026/27 já tem, e por isso os únicos disponíveis em todos os eventos. Considerando estações com todos esses meses cobertos (≥ 80 %, como na seção 5.3):

| Evento | Estações |
|---|---|
| neutro (2013) | 65 |
| fraco (2018) | 72 |
| forte (2015) | 56 |
| 2026 | 56 |
| **Em comum nos quatro (2013, 2015, 2018 e 2026)** | **19** (RS 10, PR 5, SC 4) |
| La Niña (2010) | 57 |
| Em comum nos cinco (com a La Niña) | 12 (RS 8, SC 3, PR 1) |

As estações em comum são as mesmas 19 e 12 obtidas de junho a outubro, com os arquivos até 31/10/2026. Este número serve só para dimensionar o problema. A regra de seleção das estações será definida na etapa 4 (montagem da base).

### 5.5 Estações da La Niña

- Os arquivos de 2010 e 2011 são de **78 estações** (RS 35, PR 23, SC 20), todas com código iniciado por A.
- **Todas as 78** também aparecem nos eventos de referência, e 75 delas aparecem em 2026. Por outro lado, 17 estações dos eventos de referência não têm arquivo de 2010 nem de 2011.
- Ventania (A872) e São Mateus do Sul (A874) só têm arquivo de 2011, porque foram fundadas em 15/04/2011 e 17/04/2011, segundo o cabeçalho.
- Nenhuma estação tem latitude, longitude ou altitude diferentes entre os cabeçalhos de 2010 e de 2011. Mudanças de lugar em relação aos eventos de referência são conferidas na etapa 4.

## 6. Expansão da rede de estações automáticas

Número de estações fundadas **antes de 1º de junho** de cada ano, pela **data de fundação** registrada no cabeçalho dos **147 arquivos de 2026**:

| 1º de junho de | 2002 | 2003–2006 | 2007 | 2008 | 2010 | 2013 | 2015 | 2018 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| Estações | 5 | 7 | 34 | 67 | 73 | 78 | 80 | 89 | 97 | 147 |

- A rede do Sul só ganha cobertura regional entre 2007 e 2008. Por isso, a etapa 1 escolhe eventos **a partir de 2007**.
- A contagem usa só as estações que ainda existem em 2026. Não entram as 3 estações que aparecem só nos arquivos dos eventos anteriores (A808, A847 e A866) nem as fechadas antes de 2010, que não aparecem em nenhum arquivo. Por isso os valores dos primeiros anos são um **limite inferior**. Contando as 150 estações de todos os arquivos, os números sobem pouco (ex.: 36 em 2007 e 69 em 2008), e a conclusão não muda.
- O cabeçalho registra a data de fundação em dois formatos (`2003-01-28` até 2018 e `28/01/03` de 2019 em diante). As duas formas foram lidas e dão a mesma data para cada estação.
- O salto em 2026 (de 97 para 147) vem de estações novas: **50** dos arquivos de 2026 são de estações fundadas a partir de junho de 2025 (entre 01/08/2025 e 30/04/2026), todas no RS e com código iniciado por B. São estações sem histórico nos eventos de referência. Ao todo, 58 arquivos de 2026 têm código B: essas 50, mais 5 fundadas entre fevereiro e maio de 2025 (B808, B809, B810, B812 e B825), também sem histórico, e 3 fundadas em 2016 (B803, B804 e B806, no PR), que já aparecem nos eventos forte (2016) e fraco (2018 e 2019).

## 7. Índices do ENOS

`indices_enos/RONI.ascii.txt` e `indices_enos/ONI.ascii.txt` são as cópias originais da NOAA, acessadas em 05/12/2026. A fonte, o formato e o SHA-256 estão em `dados_brutos/FONTES.md`.

- Os dois vão de DJF/1950 até **SON/2026**. Em relação à cópia anterior (acesso em 02/12/2026, até ASO/2026), a única diferença é a linha de SON/2026; os valores anteriores ficaram iguais.
- Neste estudo, os índices servem para **rotular** os eventos (etapa 1) e **validar** os resultados. Eles **nunca** entram como variável na redução de dimensionalidade.
- O índice é **trimestral**, e os dados do INMET são **horários**. A forma de juntar os dois será definida na etapa de montagem da base.

## 8. Pontos levados para a próxima etapa (limpeza)

1. Ler os **dois formatos** de data, hora e valor ausente (seção 3).
2. Decidir o que fazer com as **estações vazias**, principalmente as de 2026 (seção 5.2; eram 17 com os arquivos até 31/10/2026 e são 12 com os atuais).
3. Tratar a **falha geral de julho de 2026** (seção 5.3).
4. Definir a **regra de seleção das estações** e o mínimo de dados por mês. Exigir dados completos nos quatro eventos (2013, 2015, 2018 e 2026) deixa só 19 estações, e nos cinco (com a La Niña), só 12 (seção 5.4).
5. Lembrar que 2026/27 tem dados **só de junho a novembro** (eram junho a outubro antes da atualização de 05/12/2026): a comparação com os outros eventos fica restrita a esses meses até o INMET publicar os seguintes.

**Situação depois da etapa 3:** o item 1 foi resolvido na limpeza (`docs/03_limpeza/LIMPEZA.md`). Os itens 2 a 5 tratam de **quais estações e meses usar**, e não de valores errados; por isso passaram para a etapa 4 (montagem da base).

**Situação depois da etapa 4** (`docs/04_montagem_base/MONTAGEM_BASE.md`): os itens 2 a 5 foram resolvidos com a regra do mês válido da OMM, aplicada a cada estação e mês. Estações vazias e meses com muita falha (como julho de 2026) ficam de fora sozinhos, sem exigir as mesmas estações em todos os eventos.

**Inclusão da La Niña (02/12/2026):** os arquivos de 2010 e 2011 não trouxeram nenhum ponto novo. Têm o formato já tratado, nenhum arquivo vazio e cobertura parecida com a dos eventos de referência (seções 5.1 a 5.3). Passam pelas mesmas etapas 3 a 5, sem regra própria.

## 9. Referências

- INSTITUTO NACIONAL DE METEOROLOGIA (INMET). *Dados históricos anuais das estações automáticas*. Disponível em: <https://portal.inmet.gov.br/dadoshistoricos>. Data de referência do download: 17 nov. 2026 (2013 a 2016, 2018 e 2019), 02 dez. 2026 (2010 e 2011) e 05 dez. 2026 (2026).
- NOAA/CPC. *RONI.ascii.txt* e *oni.ascii.txt*. Acesso em: 05 dez. 2026. Ver `dados_brutos/FONTES.md`.
