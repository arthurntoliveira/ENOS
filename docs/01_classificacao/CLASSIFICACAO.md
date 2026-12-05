# Etapa 1 — Classificação dos eventos do ENOS

> Define **quais anos entram no estudo** e **qual rótulo cada um recebe** (neutro, fraco, forte e, como contraste, La Niña).
> Esta etapa vem primeiro porque é ela que decide quais anos baixar do INMET (etapa 2).

---

## 1. Pergunta do estudo

Com algoritmos de redução de dimensionalidade aplicados aos dados das estações meteorológicas do Sul do Brasil, verificar de qual padrão o **El Niño de 2026/27** mais se aproxima: de um ano **neutro**, de um **El Niño fraco** ou de um **El Niño forte**.

Para isso, cada ano de referência precisa de um rótulo com **fonte e regra explícitas**, e não de uma escolha caso a caso.

**Evento de contraste (decisão da equipe em 02/12/2026):** além das três classes, o estudo inclui um ano de **La Niña**, a fase oposta do ENOS (seção 6.6). Ele não é uma resposta possível para a pergunta, porque 2026/27 já é um El Niño. Serve para mostrar, nos gráficos da redução de dimensionalidade, qual direção corresponde a "mais El Niño" e qual a "mais La Niña". Sem ele, os três eventos de referência ficam todos do mesmo lado (neutro ou El Niño), e foi difícil interpretar os resultados.

## 2. Conceitos

| Termo | Significado |
|---|---|
| **ENOS** | El Niño–Oscilação Sul. Variação natural do Pacífico tropical com três fases: **El Niño** (mais quente que o normal), **La Niña** (mais fria) e **neutra**. |
| **Niño 3.4** | Região do Pacífico central (5° N–5° S, 120° W–170° W) usada para medir o ENOS. |
| **ONI** | *Oceanic Niño Index*. Anomalia da temperatura da superfície do mar no Niño 3.4, em média móvel de 3 meses. Foi o índice oficial da NOAA até janeiro de 2026. |
| **RONI** | *Relative Oceanic Niño Index*. Igual ao ONI, mas desconta a anomalia média de todos os trópicos (20° N–20° S) e depois é reescalado para ter a mesma amplitude do ONI. É o índice oficial da NOAA desde 01/02/2026. |
| **Trimestre móvel** | Média de 3 meses seguidos, identificada pelas iniciais dos meses: DJF = dezembro–janeiro–fevereiro, JFM = janeiro–fevereiro–março, e assim por diante. |
| **Janela do evento** | Período analisado de cada evento: **de junho de um ano a maio do ano seguinte** (ex.: 2015/16 = jun/2015 a mai/2016). |

## 3. Decisão 1 — Índice: RONI (NOAA)

**Escolha:** RONI, com o ONI registrado apenas para comparação.

**Justificativa:**

1. **É o índice oficial.** O Climate Prediction Center (CPC) da NOAA passou a usar o RONI no monitoramento e na previsão oficiais do ENOS a partir de 1º de fevereiro de 2026 (NOAA/NWS, 2026a).
2. **Permite comparar anos de épocas diferentes, que é o que este estudo faz (2010 a 2026).** O ONI mede a temperatura do Niño 3.4 em relação a uma média de 30 anos. Como o oceano tropical inteiro aqueceu, eventos recentes parecem mais fortes no ONI. O RONI desconta esse aquecimento geral. Segundo a NOAA, ele "*allows for comparison of events across the lengthy climate record*" (NOAA/NWS, 2026a) e "*ensures that a 1950 event and a 2025 event are compared equally, regardless of changing ocean temperatures*" (NOAA/NWS, 2026b).
3. **Tem base científica publicada:** L'Heureux et al. (2024) mostram que o índice relativo é menos sensível às mudanças climáticas e classifica os eventos históricos de forma mais consistente.
4. **É reproduzível:** os dados são públicos (ver `dados_brutos/FONTES.md`).

A NOAA recomenda que, ao comparar com novas análises, se informe qual índice foi usado ("*users should note which ENSO index was used*"), porque o rótulo de um evento (ex.: fraco ou moderado) pode mudar de um índice para o outro (NOAA/NWS, 2026b). Por isso, os valores do ONI aparecem ao lado dos do RONI neste documento.

## 4. Decisão 2 — Régua de intensidade: CPTEC/INPE

**Escolha:** os limiares de intensidade do CPTEC/INPE, definidos pelo **pico** do evento.

O CPTEC/INPE (Centro de Previsão de Tempo e Estudos Climáticos do Instituto Nacional de Pesquisas Espaciais) publica tabelas de ocorrência de El Niño e La Niña com três classes de intensidade (CPTEC/INPE, s.d.a; s.d.b):

| Classe | Regra do CPTEC (El Niño) |
|---|---|
| Forte | anomalia **superior a 1,5 °C** em algum mês do evento |
| Moderada | entre 1,0 °C e 1,5 °C |
| Fraca | entre 0,5 °C e 1,0 °C |

Na La Niña, os limiares são os mesmos, com sinal negativo. O CPTEC identifica os anos de ocorrência pela metodologia de Trenberth (1997), com dados de temperatura da superfície do mar do ERSST-v5. Cada evento vai de agosto de um ano a julho do seguinte, e a climatologia é a média dos 30 anos anteriores, atualizada a cada década (1981–2010 vale de 2011 em diante).

### Por que não adotar o método completo do CPTEC

| Problema | Consequência para o estudo |
|---|---|
| O último evento listado é **2015-16** na tabela do El Niño e **2017-18** na da La Niña, embora os PDFs tenham sido gerados em dezembro de 2024 (o período coberto não é informado) | Não classificam 2018/19 nem 2026/27 |
| A climatologia está **fixa em 1981–2010 desde 2011** | Infla os eventos recentes, o mesmo problema que levou a NOAA a trocar o ONI pelo RONI |
| O texto não detalha tudo (se a anomalia é mensal ou média móvel, a versão exata dos dados) | Não é possível reproduzir o cálculo exatamente para os anos que faltam |

Por isso, o estudo usa **a régua do CPTEC aplicada ao termômetro da NOAA (RONI)**. A tabela do CPTEC continua servindo de conferência para os anos que ela cobre (seção 7).

## 5. Regra final de classificação

| Item | Regra | Fonte |
|---|---|---|
| Índice | RONI trimestral | NOAA/NWS (2026a) |
| Existência de El Niño | **5 ou mais trimestres seguidos** com RONI ≥ +0,5 °C | NOAA/NWS (2026a) |
| Existência de La Niña | 5 ou mais trimestres seguidos com RONI ≤ −0,5 °C | NOAA/NWS (2026a) |
| Neutro | Nenhum episódio de El Niño nem de La Niña na janela jun → mai | Consequência das regras acima |
| Intensidade | **Pico** do RONI no episódio: **fraco** de 0,5 a menos de 1,0; **moderado** de 1,0 a menos de 1,5; **forte** a partir de 1,5 | Limiares do CPTEC/INPE |

**Convenções nos limites:**

- **Intensidade.** O CPTEC não diz a que classe pertencem os valores exatamente iguais a 1,0 ou 1,5. Este estudo adota o limite inferior fechado (1,0 = moderado; 1,5 = forte). Nenhum dos eventos escolhidos cai num limite. O único caso no período é 2009/10, com pico de exatamente 1,50.
- **Existência do episódio.** O comunicado da NOAA usa duas formulações: "0.5 degrees C **or greater**" e "**greater than** 0.5C" (NOAA/NWS, 2026a). Este estudo usa "≥ 0,5". Desde 1997, o RONI só vale exatamente ±0,50 em trimestres de La Niña (OND/2005, JJA/2007, AMJ/2010, FMA/2012 e MAM/2025). Com a outra formulação, só o episódio de 2005/06 deixaria de existir, e esse ano é anterior à rede de estações. **Nenhuma escolha deste estudo muda.**

## 6. Decisão 3 — Quais eventos: os extremos do período com estações

### 6.1 Desenho do estudo

O estudo usa **três classes**: neutro, fraco e forte. Cada classe é representada pelo seu **caso mais extremo**: o El Niño mais fraco, o El Niño mais forte e um neutro sem ambiguidade. Assim, o contraste entre as classes é o maior possível, e a escolha de cada ano segue um critério objetivo.

A essas três classes se soma **um evento de La Niña** como contraste (seção 6.6), escolhido com o mesmo cuidado: o de sinal mais claro nos meses que podem ser comparados com 2026/27.

### 6.2 Período possível: desde 2007

Só faz sentido escolher eventos para os quais existam dados das estações automáticas do INMET. Pelas datas de fundação nos cabeçalhos dos arquivos de 2026 (que só incluem as estações ainda existentes em 2026), havia 5 estações no Sul em 1º de junho de 2002, **7 de 2003 a 2006**, poucas demais para cobrir a região: **7 estações no Sul em 1º de junho de 2006**, 34 em 1º de junho de 2007 e **67 em 1º de junho de 2008** (ver `docs/02_dados_brutos/DADOS_BRUTOS.md`, seção 6). Portanto, os eventos são escolhidos **a partir de 2007**.

### 6.3 Todos os El Niños desde 1997

Calculados com a regra da seção 5 a partir de `dados_brutos/indices_enos/` (acesso em 05/12/2026; até ASO/2026, os valores são iguais aos do acesso de 02/12/2026, usado na decisão):

| El Niño | Episódio pelo RONI | Trimestres | Pico do RONI | Classe | Pico do ONI (classe) | Rede regional? (seção 6.2) |
|---|---|---|---|---|---|---|
| 1997/98 | AMJ/1997 – MAM/1998 | 12 | 2,28 | Forte | 2,37 (forte) | Não |
| 2002/03 | JJA/2002 – DJF/2003 | 7 | 1,33 | Moderado | 1,19 (moderado) | Não |
| 2004/05 | JJA/2004 – DJF/2005 | 7 | **0,71** | Fraco | 0,71 (fraco) | Não |
| 2006/07 | ASO/2006 – DJF/2007 | 5 | 0,91 | Fraco | 0,88 (fraco) | Não |
| 2009/10 | ASO/2009 – FMA/2010 | 7 | 1,50 | Forte (no limite) | 1,50 (forte) | Sim |
| **2015/16** | FMA/2015 – MAM/2016 | 14 | **2,25** | **Forte** | 2,59 (forte) | Sim |
| **2018/19** | SON/2018 – MAM/2019 | 7 | **0,82** | **Fraco** | 1,05 (moderado) | Sim |
| 2023/24 | JJA/2023 – JFM/2024 | 8 | 1,42 | Moderado | 1,99 (forte) | Sim |
| *2026/27 (em andamento)* | MJJ/2026 – SON/2026 (ainda aberto) | 5 até agora | 2,15 até agora | Forte até o momento | 2,73 (forte) | Sim (evento em estudo) |

Pelo ONI, 2019/20 também seria um El Niño fraco (pico 0,75). Pelo RONI, ele não é El Niño. A NOAA cita esse ano entre os reclassificados (NOAA/NWS, 2026b).

2026/27 entrou na tabela no acesso de 05/12/2026, quando completou 5 trimestres e o episódio se confirmou (seção 7). Ele é o evento em estudo, e não um candidato a referência.

**Resultado:**

- **Forte → 2015/16.** É o El Niño mais forte desde 2007 e, até a data de acesso, do século XXI (2026/27, ainda em andamento, estava em 2,15 em SON/2026). Desde 1997, só o de 1997/98 o supera, e por muito pouco (2,28 contra 2,25); antes dele, o de 1982/83 chegou a 2,40. Os dois são anteriores à rede de estações.
- **Fraco → 2018/19.** É o El Niño mais fraco desde 2007. O de 2004/05 (0,71) é mais fraco, mas é anterior à rede regional (em 1º de junho de 2004 havia só 7 estações no Sul).

### 6.4 Neutro

Janelas jun → mai sem nenhum episódio, de 2000 a 2025:

| Janela | RONI (mín. a máx.) | ONI (mín. a máx.) | Rede regional? (seção 6.2) | Observação |
|---|---|---|---|---|
| 2001/02 | −0,32 a 0,22 | −0,33 a 0,30 | Não | — |
| 2003/04 | −0,24 a 0,25 | −0,13 a 0,34 | Não | — |
| 2012/13 | −0,57 a 0,43 | −0,30 a 0,39 | Sim | Passa do limiar de La Niña no RONI (−0,57), sem formar episódio |
| **2013/14** | **−0,48 a 0,15** | **−0,45 a 0,35** | Sim | **Neutro pelos dois índices e pela tabela do CPTEC** |

Em 2016/17 e 2024/25, só o ONI fica neutro; pelo RONI há La Niña. Por isso, esses anos ficam fora da lista.

**Resultado: Neutro → 2013/14.** É o único ano do período com estações em que nenhum trimestre passa de ±0,5 pelo RONI nem pelo ONI. 2012/13 também não tem episódio por nenhum dos dois índices e não aparece nas tabelas do CPTEC, mas o RONI passa do limiar de La Niña em dois trimestres (DJF/2013 −0,55 e JFM/2013 −0,57). Ressalva: o RONI chega a −0,48 no início da janela (MJJ/2013 e JJA/2013), perto do limiar de La Niña (−0,5).

### 6.5 Evento não usado: 2023/24

2023/24 é um evento **intermediário**: moderado pelo RONI (1,42) e forte pelo ONI (1,99). Como o desenho usa apenas os extremos de cada classe, ele foi **excluído do estudo**, e os seus dados não foram mantidos. A diferença entre os índices nesse evento é a que a NOAA atribui à parcela de aquecimento geral do oceano: +1,5 °C no RONI contra +2,1 °C no ONI (NOAA/NWS, 2026b). Os valores da circular diferem dos picos trimestrais dos arquivos (1,42 e 1,99, como na tabela acima); a circular não diz como chegou a eles.

### 6.6 La Niña (evento de contraste)

**Por que entra.** Decisão da equipe de pesquisa (02/12/2026), descrita na seção 1. Os eventos de referência só cobrem o lado "neutro ou El Niño" do ENOS. Um evento do lado oposto dá aos gráficos um polo de comparação.

**Critérios de escolha**, na ordem:

1. Ser La Niña pela regra da seção 5 (RONI ≤ −0,5 por 5 ou mais trimestres seguidos; NOAA/NWS, 2026a).
2. Ter **sinal forte e sem ambiguidade nos meses que podem ser comparados com 2026/27** (hoje junho a novembro, trimestres MJJ a OND; na decisão de 02/12/2026, junho a outubro, trimestres MJJ a SON). Um evento que só se forma no fim desse período não serviria de contraste nos meses anteriores.
3. Os dois índices (RONI e ONI) concordarem nesses meses, como nos outros eventos do estudo.
4. Haver rede de estações com cobertura regional (seção 6.2).

**Todas as janelas jun → mai com La Niña desde 2007**, calculadas a partir de `dados_brutos/indices_enos/` (acesso em 05/12/2026; os valores desses anos são iguais aos do acesso de 02/12/2026). "Jun–nov" é a média dos trimestres MJJ a OND (centrados de junho a novembro):

| Janela | Episódio pelo RONI | Pico RONI | Pico ONI | Média jun–nov RONI | Média jun–nov ONI | Trimestres jun–nov com ONI ≤ −0,5 | Estações em 1º/jun |
|---|---|---|---|---|---|---|---|
| 2007/08 | JJA/2007 – AMJ/2008 | −1,73 | −1,76 | −0,93 | −0,95 | 4 de 6 | **34** |
| 2008/09 | OND/2008 – FMA/2009 | −0,96 | −0,89 | −0,35 | −0,38 | 2 de 6 | 67 |
| **2010/11** | AMJ/2010 – AMJ/2011 | **−1,63** | **−1,57** | **−1,39** | **−1,24** | **6 de 6** | 73 |
| 2011/12 | ASO/2011 – FMA/2012 | −1,02 | −1,02 | −0,60 | −0,66 | 4 de 6 | 76 |
| 2016/17 | JJA/2016 – DJF/2017 | −0,96 | −0,51 | −0,79 | −0,31 | 1 de 6 | 83 |
| 2017/18 | ASO/2017 – MAM/2018 | −1,14 | −0,76 | −0,52 | −0,15 | 1 de 6 | 88 |
| 2020/21 | AMJ/2020 – FMA/2023 (um só episódio de 35 trimestres) | −1,46 | −1,11 | −1,05 | −0,63 | 3 de 6 | 92 |
| 2021/22 | (mesmo episódio) | −1,26 | −0,91 | −0,87 | −0,57 | 3 de 6 | 92 |
| 2022/23 | (mesmo episódio) | −1,10 | −0,89 | −1,00 | −0,80 | 6 de 6 | 92 |
| 2024/25 | JAS/2024 – MAM/2025 | −1,10 | −0,46 | −0,64 | −0,07 | 0 de 6 | 92 |
| 2025/26 | JAS/2025 – JFM/2026 | −1,04 | −0,61 | −0,68 | −0,33 | 2 de 6 | 97 |

Os picos são o menor valor de cada índice na janela. As médias estão arredondadas para 2 casas; quando a terceira casa é exatamente 5, o arredondamento é para longe do zero (ex.: 2022/23, RONI −0,995 → −1,00; 2007/08, ONI −0,945 → −0,95).

As estações em 1º de junho são as fundadas **antes** dessa data, pela data de fundação nos cabeçalhos dos arquivos de 2026 (mesmo critério da etapa 2, seção 6, que mostra parte desses anos). Em 2016, uma estação foi fundada exatamente em 01/06 (B806) e não entra na contagem.

As janelas de 2009/10 e 2019/20 não estão na tabela: só o último trimestre delas (AMJ/2010, −0,50; AMJ/2020, −0,55) é o início de um episódio de La Niña, que pertence à janela seguinte.

**Registro da decisão (02/12/2026).** A escolha foi feita quando 2026/27 só tinha dados até outubro. Nessa época, as médias eram de junho a outubro (MJJ a SON): 2010/11 também ficava em primeiro pelos dois índices (−1,34 no RONI e −1,17 no ONI), e só 2010/11 e 2022/23 tinham ONI ≤ −0,5 nos 5 trimestres (2022/23 com −0,98 no RONI). Com novembro (OND), a ordem dos outros anos muda um pouco (no RONI, 2020/21 passa à frente de 2022/23), mas **a conclusão não muda**.

**Resultado: La Niña → 2010/11.**

- É a La Niña com **o sinal mais forte de junho a novembro** pelos dois índices (média −1,39 no RONI e −1,24 no ONI), e a única, com 2022/23, em que os dois índices marcam La Niña nos 6 trimestres desses meses.
- O pico é **forte** pela régua do estudo, nos dois índices (RONI −1,63; ONI −1,57). A tabela do CPTEC lista 2010-2011 como La Niña **moderada** (CPTEC/INPE, s.d.b). A diferença vem do cálculo próprio do CPTEC (seção 4). Como o evento entra como **contraste**, e não como classe de intensidade, o rótulo usado é só "La Niña".
- É um episódio **isolado** dentro da sua janela: começa em AMJ/2010, o último trimestre da janela anterior, e termina em AMJ/2011.

**Por que não os outros:**

- **2007/08** tem o maior pico do período (−1,73), mas forma-se tarde: em junho a agosto de 2007 o RONI está em −0,44 a −0,79 e o ONI só passa de −0,5 em JAS. Além disso, a rede tinha só 34 estações em junho de 2007, menos da metade da de 2010.
- **2020/21, 2021/22 e 2022/23** são partes de **um único episódio de quase três anos** pelo RONI (AMJ/2020 a FMA/2023). Um ano no meio de uma La Niña longa pode carregar efeitos dos anos anteriores e não representar uma La Niña típica. Em 2020/21 e 2021/22 o ONI ainda fica neutro em parte de junho a novembro (MJJ a JAS). 2022/23 tem os dois índices de acordo, mas com sinal mais fraco que 2010/11 (−1,00 contra −1,39 no RONI).
- **2008/09 e 2011/12** formam-se só na primavera (OND/2008 e ASO/2011) e têm sinal fraco de junho a novembro (média do RONI de −0,35 e −0,60). 2011/12 também vem logo depois da janela de 2010/11.
- **2016/17, 2017/18, 2024/25 e 2025/26** são fracos ou ausentes pelo ONI nos meses comparados.

**Pontos de atenção em 2010/11** (devem ser declarados):

- A janela vem logo depois do **El Niño de 2009/10** (ASO/2009 a FMA/2010, seção 6.3). A troca de fase foi rápida: o RONI já está em −0,97 em MJJ/2010.
- O RONI de AMJ/2010 é exatamente −0,50. Pela formulação "menor que −0,5", o episódio começaria um trimestre depois (MJJ/2010). A janela começa em junho de qualquer forma, então nada muda.
- Depois da janela vem outra La Niña (ASO/2011 a FMA/2012), que fica **fora** do período analisado.

## 7. Resultado da classificação

| Rótulo | Evento | Janela analisada | Pico do RONI | Pico do ONI | Tabela do CPTEC | Pasta |
|---|---|---|---|---|---|---|
| **Neutro** | 2013/14 | jun/2013 – mai/2014 | −0,48 a 0,15 (sem episódio) | −0,45 a 0,35 (sem episódio) | Não listado (neutro) | `dados_brutos/neutro/` |
| **Fraco** | 2018/19 | jun/2018 – mai/2019 | 0,82 | 1,05 | Não listado (o último El Niño da tabela é 2015-16) | `dados_brutos/fraco/` |
| **Forte** | 2015/16 | jun/2015 – mai/2016 | 2,25 | 2,59 | **Forte** | `dados_brutos/forte/` |
| **La Niña** (contraste) | 2010/11 | jun/2010 – mai/2011 | −1,63 | −1,57 | Moderada | `dados_brutos/la_nina/` |
| *Em estudo* | 2026/27 | jun/2026 – mai/2027 | 2,15 até SON/2026 | 2,73 até SON/2026 | Não cobre | `dados_brutos/2026/` |

**Robustez:** neutro e forte recebem o mesmo rótulo pelo RONI, pelo ONI e pela tabela do CPTEC. O fraco é fraco pelo RONI, mas moderado pelo ONI, com pico (1,05) logo acima do limite, e não aparece na tabela do CPTEC, cujo último El Niño listado é 2015-16. A La Niña de 2010/11 é La Niña pelas três fontes; só a intensidade muda (forte pelos índices da NOAA com a régua do estudo, moderada pelo CPTEC), e ela não é usada como rótulo.

### Situação de 2026/27 (acesso em 05/12/2026)

| Trimestre | AMJ | MJJ | JJA | JAS | ASO | SON |
|---|---|---|---|---|---|---|
| RONI | 0,49 | 0,97 | 1,36 | 1,69 | 2,01 | 2,15 |
| ONI | 0,95 | 1,39 | 1,80 | 2,16 | 2,51 | 2,73 |

- Pelo RONI, há **5 trimestres seguidos** ≥ +0,5 (MJJ a SON). Pela regra da NOAA (5 trimestres), o **episódio de El Niño está confirmado**. Pelo ONI, que já passa de 0,5 em AMJ, são 6 trimestres (AMJ a SON).
- O pico até agora (2,15 no RONI e 2,73 no ONI, ambos em SON/2026) está na faixa **forte**. O episódio ainda não terminou, então o pico pode mudar.
- Situação: **"El Niño em andamento, intensidade forte até o momento"**. O rótulo de 2026/27 não entra na análise, porque é justamente o que se quer investigar.
- Registro: no acesso de 02/12/2026, o último trimestre publicado era ASO/2026 (RONI 2,01; ONI 2,51). O RONI tinha só 4 trimestres seguidos ≥ +0,5, e o episódio ainda não estava confirmado. A atualização de 05/12/2026 só acrescentou SON/2026; os valores anteriores não mudaram.

## 8. Limitações

1. **Um evento por classe.** O resultado indica a semelhança de 2026/27 com **aqueles anos específicos**, que também têm variações de tempo próprias, sem relação com o ENOS. Não indica a semelhança com "todos os El Niños fracos" ou "todos os fortes".
2. **2026/27 está incompleto.** Há dados do INMET só até novembro de 2026, e o RONI só até SON/2026.
3. **Os índices são revisados.** A NOAA ajusta os valores mais recentes. Os números deste documento valem para o acesso de 05/12/2026.
4. **Combinação de fontes.** A classificação junta o índice da NOAA com os limiares do CPTEC. O CPTEC aplica esses limiares a um cálculo próprio, então a combinação é uma escolha deste estudo e deve ser declarada como tal.
5. **A La Niña é um só evento**, anterior ao período dos eventos de referência (2010/11 contra 2013–2019) e logo depois de um El Niño. Ela serve para orientar a comparação, e não para descrever "a La Niña" em geral.
6. **O índice é rótulo, não variável.** Na redução de dimensionalidade, o RONI e o ONI servem só para rotular e validar. Se entrassem como variável, aproximariam os anos com índice parecido por construção, e não por semelhança do clima no Sul.

## 9. Referências

Cópias dos documentos, origem exata e trechos usados: `docs/referencias/` (uma pasta por referência, com um `FONTE.md`).

- CPTEC/INPE. *Ocorrência do El Niño*. Cachoeira Paulista: CPTEC/INPE, [s.d.]a. Disponível em: <https://clima.cptec.inpe.br/pdfs/el_nino.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/CPTEC_INPE_Ocorrencia_El_Nino/`.
- CPTEC/INPE. *Ocorrência da La Niña*. Cachoeira Paulista: CPTEC/INPE, [s.d.]b. Disponível em: <https://clima.cptec.inpe.br/pdfs/la_nina.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/CPTEC_INPE_Ocorrencia_La_Nina/`.
- L'HEUREUX, M. L. et al. A Relative Sea Surface Temperature Index for Classifying ENSO Events in a Changing Climate. *Journal of Climate*, v. 37, n. 4, p. 1197–1211, 2024. DOI: 10.1175/JCLI-D-23-0406.1. Consultado o resumo no repositório da NOAA (<https://repository.library.noaa.gov/view/noaa/67067>). Pasta: `docs/referencias/LHeureux_et_al_2024_RONI_Journal_of_Climate/` (sem o PDF).
- NOAA/NWS. *Public Information Statement 26-05*: Implementing a Relative Oceanic Niño Index effective February 1, 2026. Silver Spring: National Weather Service, 13 jan. 2026a. Disponível em: <https://weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/NOAA_NWS_2026a_PNS_26-05_RONI/`.
- NOAA/NWS. *Relative Oceanic Niño Index (RONI)*: Information Circular. NOAA National Weather Service, Climate Services, maio 2026b. Disponível em: <https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/pdf/roni-info-may-2026.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/NOAA_NWS_2026b_Circular_Informativa_RONI/`.
- NOAA/CPC. *RONI.ascii.txt* e *oni.ascii.txt*. Acesso em: 05 dez. 2026 (acesso anterior, usado na decisão: 02 dez. 2026). Cópias e detalhes em `dados_brutos/FONTES.md`.
- TRENBERTH, K. E. The Definition of El Niño. *Bulletin of the American Meteorological Society*, v. 78, p. 2771–2777, 1997. (Citado pelo CPTEC/INPE como base da sua metodologia; não consultado diretamente.)
