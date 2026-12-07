# Etapa 4 — Montagem da base

> Transforma a base **diária** limpa (etapa 3) em **uma única tabela mensal**, pronta para a redução de dimensionalidade.
> Cada linha é **uma estação em um mês de um evento**. As colunas trazem as **anomalias** das 5 variáveis e os **rótulos** (classe, evento, RONI e ONI).
> Script: `scripts/montagem_base.py`. Saídas: `dados_processados/montagem_base/`. Contagens geradas pelo script: `dados_processados/montagem_base/relatorio_montagem.md`.
> Números atualizados em 05/12/2026, com os dados de 2026 até 30/11/2026 e o RONI e o ONI até SON/2026, e revistos em 07/12/2026, depois da correção do controle de qualidade da chuva na etapa 3 (seção 10).

---

## 1. Caminho dos dados nesta etapa

```
base diária limpa (etapa 3)
  │
  ├─ 1. conferência da pressão entre estações vizinhas ............ seção 4
  ├─ 2. valor mensal de cada variável (regra 3/5 da OMM) .......... seção 5
  ├─ 3. média de referência ("normal") de cada estação e mês ...... seção 6
  ├─ 4. anomalia = valor do mês − normal .......................... seção 6
  └─ 5. rótulos: classe, evento, RONI e ONI ....................... seção 7
  │
  ▼
base_analise.csv  (uma linha por estação × mês × evento)
```

## 2. Decisões tomadas antes da montagem

| Decisão | Escolha | Motivo |
|---|---|---|
| O que é cada linha | **Uma estação em um mês de um evento** (ex.: "Santa Maria, setembro, 2015/16") | Exigir as mesmas estações com todos os meses de junho a novembro nos 4 eventos sem a La Niña deixaria só **2 estações** com a regra 3/5 adotada, e com a La Niña só **1** (seção 3; com uma regra mais folgada, 3 e 1). Com uma linha por estação-mês, cada mês válido entra por conta própria |
| Escala de tempo | **Mensal** | É a escala em que o efeito do ENOS no clima costuma ser analisado. Os dias isolados carregam muita variação do tempo (frentes, chuvas isoladas) sem relação com o ENOS |
| Valores ou anomalias | **Anomalias** | Com valores brutos, os pontos se agrupariam por **lugar** (serra × litoral) e **época do ano** (julho × outubro), e não pelo ENOS |
| Normal usada na anomalia | **Média dos 3 eventos de referência**, exigindo o mês válido nos 3 | É a mais rigorosa. Com apenas 2 eventos, as anomalias desses dois ficariam espelhadas (+x e −x) |
| La Niña (2010/11) e 2026/27 na normal | **Não entram**: são comparados com a normal dos 3 eventos de referência | 2026 não pode influenciar a própria referência. A La Niña, incluída depois como contraste, segue a mesma lógica e preserva a base já montada (seção 6.3) |
| Papel do RONI e do ONI | **Rótulo**, nunca variável da redução de dimensionalidade | Como variável, aproximariam os pontos pelo valor do índice, e o resultado seria circular. Como rótulo, servem para colorir os pontos e validar o resultado depois (etapa 1, seção 8) |
| Chuva | **Média diária** (mm/dia) sobre os dias medidos, com a mesma regra 3/5 das outras variáveis | A regra da OMM para o **total** do mês exige o mês completo e deixaria só 18 estação-mês em 2026, contra 72 com a regra adotada (seção 5.2) |

## 3. Por que não usar "as mesmas estações em todos os eventos"

Exigindo as 5 variáveis válidas em **todos** os meses de junho a novembro (os meses que 2026/27 já tem), em todos os eventos:

| Regra do mês válido | Estações que sobram nos 4 eventos (sem a La Niña) | Nos 5 eventos (com a La Niña) |
|---|---|---|
| Regra 3/5 da OMM, a adotada (seção 5.1) | 2 | 1 |
| Mesma regra, sem a chuva | 7 | 4 |
| Até 10 dias faltando e menos de 5 seguidos (mais folgada que a da OMM) | 3 | 1 |
| Mesma regra, sem a chuva | 10 | 7 |

As contas usam a base diária depois da conferência da pressão (seção 4). Com a regra mais folgada, sem a conferência os números são os mesmos, e com junho a outubro (os meses disponíveis antes de 05/12/2026) o resultado também era 3 e 10.

As causas são três: a chuva é a variável com mais falhas, julho de 2026 teve uma falha geral (etapa 2, seção 5.3) e 58 das 147 estações de 2026 têm código B, a maioria sem histórico nos eventos de referência (etapa 2, seção 6). Com 2 ou 3 estações (ou 1, com a La Niña), a análise seria inviável. Por isso cada linha passou a ser uma estação-mês. A etapa 2 (seção 5.4) mostra o mesmo problema pela cobertura horária.

## 4. Conferência da pressão entre estações vizinhas

### 4.1 Por que esta conferência está aqui, e não na limpeza

A limpeza (etapa 3) olha **cada hora de cada estação**. Um sensor de pressão que se desregula aos poucos, ou uma estação que muda de lugar, não gera nenhuma hora absurda: todos os valores parecem normais. O erro só aparece quando se **compara com as vizinhas ao longo de meses**, e para isso é preciso o histórico dos eventos de referência. Por isso a conferência foi feita nesta etapa, antes do cálculo mensal.

### 4.2 Como foi descoberta

Ao conferir as primeiras anomalias de 2026, Rio Grande (A802) mostrou pressão **cerca de 6 hPa abaixo** do normal em julho, muito além da variação regional. A comparação com Jaguarão (A836), a vizinha, revelou o motivo:

| Período | Diferença de pressão Rio Grande − Jaguarão (média mensal) |
|---|---|
| 2013 a 2019 | sempre entre **≈ +2,5 e +3,3 hPa** (pela base diária, o menor valor é +2,48 hPa, em maio de 2014) |
| 2026 | cai a partir de abril e fica negativa de maio a outubro: +0,7 em janeiro, +0,8 em fevereiro, +0,5 em março, +0,1 em abril, −0,9 em maio, −1,1 em junho, −1,5 em julho, −0,6 em agosto, −1,2 em outubro; volta a +0,1 em novembro |

A diferença foi calculada só com as horas em que **as duas** estações mediram, a partir dos arquivos horários brutos (média das diferenças horárias do mês). Setembro de 2026 tem poucas horas em comum (129) e ficou de fora.

As duas estações estão sob o mesmo tempo, então a diferença entre elas deveria ficar estável. Uma mudança de cerca de 4 hPa, que aparece ao longo de 2026, indica **sensor desregulado**. A comparação com mais vizinhas (seção 4.3) mostrou que o defeito é de Rio Grande, e não de Jaguarão. Em novembro de 2026 a diferença subiu para +0,1 hPa, ainda abaixo da faixa de 2013 a 2019. Na conferência da seção 4.3, a mediana dos desvios de Rio Grande nesse mês foi −2,4 hPa, abaixo do limite de 2,5 hPa, e o mês não foi marcado. Isso não muda a base: Rio Grande não tem normal de novembro.

O caso oposto confirma o método. Erechim (A828) teve anomalia de −3,3 hPa em agosto de 2026, mas Passo Fundo (−3,1) e Teutônia (−3,1) também. A diferença Erechim − Passo Fundo ficou no padrão de sempre: entre −9,9 e −8,9 hPa de 2013 a 2019, e −9,7 hPa em agosto de 2026. Ali a pressão baixa foi **real**.

### 4.3 Regra aplicada

Para cada estação, cada vizinha e cada mês:

1. **Vizinhas:** estações a até **150 km**, pela posição do cabeçalho mais recente de cada uma. Andrade et al. (2025, p. 7) usam 75 km nos seus testes espaciais. Aqui o raio é maior por dois motivos: a pressão varia de forma muito suave no espaço, bem mais que a chuva ou a temperatura, e com 75 km muitas estações ficariam sem vizinhas suficientes. O raio de 150 km é uma **escolha deste estudo**, e o resultado nos eventos de referência mostra que ele funciona: 99 % dos pares concordam dentro de 1,5 hPa (ver abaixo).
2. **Histórico do par:** a mediana da diferença diária de pressão (estação − vizinha) nos **eventos de referência**, no mesmo mês do ano. Exige pelo menos 60 dias em comum no histórico, e 20 dias do mesmo mês do ano (se não houver, usa todo o histórico do par). A La Niña e 2026 **não** entram no histórico: são os meses avaliados contra ele. Os meses dos eventos de referência também são avaliados, contra um histórico que os inclui.
3. **Desvio do mês:** a mediana da diferença diária no mês avaliado (pelo menos 10 dias em comum) menos o histórico do par.
4. **Julgamento:** a estação é marcada se a **mediana dos desvios entre todas as suas vizinhas** passar de **2,5 hPa**, com pelo menos **2 vizinhas**. Com uma só não dá para saber qual das duas está errada. (Andrade et al., 2025, exigem 3 vizinhas; aqui são 2 para que mais estações possam ser conferidas.)
5. **Repetição:** marca-se a pior estação do mês, ela é retirada das comparações, e o teste se repete até nenhuma passar do limite. Assim, uma estação com defeito não faz suas vizinhas parecerem defeituosas. A repetição até não sobrar caso também aparece em Andrade et al. (2025, p. 6), no filtro de valores discrepantes de cada estação: "o processo é repetido iterativamente até que outliers não sejam mais identificados". A retirada da pior estação a cada rodada é uma escolha deste estudo; a descrição dos testes espaciais de Andrade et al. (p. 6–8) não tem essa etapa.

**Por que usar a mediana:** a mediana não é puxada por poucos dias estranhos (um dia de frente fria passando numa estação antes da outra, por exemplo). Só um desvio que dura o mês todo, como o de um sensor desregulado, muda a mediana.

**Por que 2,5 hPa:** nos eventos de referência, 99 % dos desvios entre pares ficam em até **1,5 hPa** (mediana 0,1). O limite fica bem acima do que o tempo explica. Os desvios marcados foram de 2,55 a 23,8 hPa. Também é uma escolha deste estudo, baseada nessa distribuição.

**Base na literatura:** o documento da OMM sobre valores mensais (WMO/TD-No. 341, 1989, seção IV.2, p. 3) lista entre as causas **não climáticas** de mudança numa série a "Station/sensor relocation" (mudança de lugar da estação ou do sensor) e os "Instrument effects e.g. drift, calibration" (sensor desregulado), e, na p. 4, admite a comparação entre estações para investigá-las ("*If desired, interstation comparisons may be made*"). O teste desta seção é uma forma dessa comparação.

### 4.4 O que é removido

| Situação | O que sai |
|---|---|
| Pressão marcada e cabeçalho do arquivo **igual** ao do evento de referência mais recente da estação | **Só a pressão** daquele mês (sensor com defeito) |
| Pressão marcada e cabeçalho **diferente** desse (mais de 1 km ou mais de 10 m de altitude). Quando a marcação é no próprio evento de referência mais recente da estação, a comparação é com os cabeçalhos de todos os outros eventos (a maior distância e a maior diferença de altitude) | **Todas as variáveis** daquele mês: a estação **mudou de lugar**, e temperatura, umidade e chuva também passam a ser de outro local |
| Pressão marcada numa estação sem nenhum evento de referência | **Só a pressão** (não há cabeçalho de referência para comparar; como a estação não tem normal, isso não afeta a base) |

A diferença no cabeçalho sozinha **não** basta para dizer que a estação mudou: muitos cabeçalhos só ganharam mais casas decimais ou tiveram a altitude remedida. Curitibanos (A860), por exemplo, tem 118 m de diferença de altitude entre cabeçalhos, mas a pressão não mudou. Por isso a mudança só é considerada quando a pressão a confirma.

### 4.5 Resultado

47 estação-mês marcados entre os 4 009 estação-mês avaliados com pelo menos 2 vizinhas (28 708 pares estação × vizinha × mês; lista completa em `pressao_marcados.csv`): 30 de 2026/27, 11 da La Niña e 6 dos eventos de referência. Em 30 deles o cabeçalho mudou (saem todas as variáveis); nos outros 17 sai só a pressão.

Histórico: antes da inclusão da La Niña eram 30 entre 22 666, e esses 30 continuam exatamente os mesmos. Antes da atualização de 05/12/2026 eram 41 entre 28 152. Os 41 continuam marcados, com o mesmo destino; os 6 novos são todos de novembro de 2026 (A804, A810, A819, A837, A898 e B804). Com a revisão dos dados pelo INMET, mudou o desvio de dois casos de outubro de 2026: Santana do Livramento (+12,48 → +9,95 hPa) e Laranjeiras do Sul (−7,40 → −7,30 hPa).

| Estação | Evento | Meses | Desvio (hPa) | Diagnóstico | O que saiu |
|---|---|---|---|---|---|
| Santana do Livramento (A804) | 2010/11, 2013/14, 2018/19, 2026/27 | jun–set e nov/2010 a mai/2011; jun, nov e dez/2013; out e nov/2018; jun, out e nov/2026 | −15,7 a +9,95 | mudou de lugar mais de uma vez (cabeçalhos até 23 km e 132 m diferentes) | todas as variáveis |
| Santa Rosa (A810) | 2026/27 | set–nov | −5,8 | mudou de lugar (5,4 km, +56 m) | todas as variáveis |
| Castro (A819) | 2026/27 | ago–nov | −3,2 | mudou de lugar (4,8 km, +22 m) | todas as variáveis |
| Laranjeiras do Sul (B804) | 2026/27 | ago–nov | −7,3 | mudou de lugar (0,9 km, +54 m) | todas as variáveis |
| Rio Grande (A802) | 2026/27 | jun–ago, out | −3,4 | sensor desregulado | pressão |
| Canguçu (A811) | 2026/27 | jun, jul | −2,9 | sensor desregulado | pressão |
| Soledade (A837) | 2026/27 | ago–nov | +2,7 | sensor desregulado | pressão |
| Campos Novos (A898) | 2018/19 e 2026/27 | fev/2019; jun–nov/2026 | −16,6 e −23,7 | desvio grande sem mudança no cabeçalho | pressão |

Os desvios de cada linha são a mediana dos meses marcados (para Santana do Livramento, o menor e o maior). Distância e altitude do diagnóstico de Santa Rosa, Castro e Laranjeiras do Sul: cabeçalho de 2026 comparado com o do evento de referência mais recente da estação (2018/19). Fora Santana do Livramento, todos os casos são de **2026**, menos Campos Novos em fevereiro de 2019.

**Na La Niña, só Santana do Livramento foi marcada**, em 11 dos 12 meses, com pressão cerca de 15 hPa abaixo do histórico (equivale a cerca de 130 m a mais de altitude). Em outubro de 2010 o desvio foi só −0,7 hPa e o mês não foi marcado; isso não tem efeito, porque a estação não tem normal e não entra na base em nenhum evento. Tirando Santana do Livramento, os pares da La Niña concordam quase tanto quanto os da referência:

| Grupo | Mediana | p90 | p99 | Maior desvio |
|---|---|---|---|---|
| Eventos de referência | 0,1 | 0,45 | 1,5 | — |
| La Niña, sem Santana do Livramento | 0,2 | 0,7 | 1,3 | 2,2 |
| 2026/27 | 0,7 | 3,5 | 24,1 | — |

Desvio absoluto de cada par estação × vizinha no mês, em hPa, antes de retirar os marcados. Na linha da La Niña, os pares de Santana do Livramento ficam de fora tanto como estação quanto como vizinha. A diferença pequena entre a La Niña e a referência é esperada, porque o histórico vem de outros anos (2013 a 2019). Campos Novos tem um desvio de mais de 20 hPa sem mudança no cabeçalho, o que equivale a cerca de 200 m de altitude: é provável que a estação tenha mudado de lugar sem o cabeçalho ser atualizado. Como ela não entra na base final por outros motivos, isso não muda o resultado.

Efeito na base final: **2 linhas de 2026 saíram** (Rio Grande em julho e Canguçu em junho), as mesmas de antes da atualização com novembro. As demais estações marcadas já ficariam de fora por outros motivos (mês incompleto ou sem normal), inclusive nos 6 casos novos de novembro. Santana do Livramento e Campos Novos não aparecem na base final em nenhum evento.

## 5. Valor mensal de cada variável

### 5.1 Regra do mês válido (OMM)

O documento técnico da OMM sobre o cálculo de valores mensais (WMO/TD-No. 341, 1989, seção V.1, p. 5) define a **regra 3/5**:

> "If more than 3 consecutive daily values are missing or more than 5 daily values in total in a given month are missing, the monthly mean should not be computed and the year-month mean should be considered as missing."

Ou seja: o mês **não** é calculado se faltarem **mais de 5 dias no total** ou **mais de 3 dias seguidos**. A regra é aplicada **a cada variável separadamente**, e a linha só entra na base se as **5** variáveis forem válidas naquele mês.

Antes de contar as faltas, o calendário de cada estação é completado dia a dia dentro da janela do evento: um dia que não aparece na base diária conta como dia sem medição. Em 2026/27, a janela é cortada no fim do último mês com dados publicados (novembro de 2026).

| Variável mensal | Cálculo | Unidade |
|---|---|---|
| `chuva_mm_dia` | média da chuva diária nos dias medidos (seção 5.2) | mm/dia |
| `tmax_c` | média das temperaturas máximas diárias | °C |
| `tmin_c` | média das temperaturas mínimas diárias | °C |
| `ur_pct` | média da umidade relativa diária | % |
| `pressao_hpa` | média da pressão diária ao nível da estação | hPa |

Diferenças em relação ao documento da OMM, declaradas aqui:

- **Pressão:** a OMM calcula a média diária com as leituras de 00, 06, 12 e 18 UTC (WMO/TD-No. 341, seção V.1.d, p. 6). Aqui a média diária usa as **24 leituras horárias** (com pelo menos 20, etapa 3). Com dados horários, a média de 24 horas representa o dia melhor que 4 leituras.
- **Umidade relativa:** a OMM sugere a média mensal da umidade **máxima e mínima** diárias (Tabela 2, p. 6–7). Aqui se usa a média mensal da umidade **média** diária, com a mesma regra 3/5.

No script, todos os cálculos (médias mensais, normais e anomalias) são feitos com **precisão total**. Os valores só são arredondados ao gravar os arquivos, para que os arredondamentos não se acumulem. As tabelas de conferência deste documento (médias e desvios padrão por evento, seções 6.4 e 8.3, e a verificação espacial da limitação 4) foram calculadas a partir das anomalias **já arredondadas** de `base_analise.csv` (2 casas na chuva e nas temperaturas, 1 na umidade e na pressão), que são as que seguem para as próximas etapas; a diferença para a precisão total fica no máximo na segunda casa decimal (por exemplo, média da chuva do neutro de junho a novembro: −0,40 mm/dia com as anomalias gravadas e −0,39 com precisão total).

### 5.2 A chuva: média diária em vez de total do mês

Para o **total** de chuva do mês, a OMM é mais rígida que a regra 3/5 (WMO/TD-No. 341, seção V.1.a, p. 5): o total "should be based on a full month's data", aceitando no lugar de dias isolados apenas totais acumulados de até 3 dias, e:

> "If any daily totals are missing and the corresponding accumulated totals are also missing, the monthly total should not be computed and the year-month total should be considered as missing."

**Por que a regra é rígida:** se faltar 1 dia, não dá para saber se nele choveu 0 ou 80 mm. O total do mês fica indefinido.

**Por que ela inviabiliza este estudo:** as falhas da rede do INMET às vezes atingem quase todas as estações ao mesmo tempo. Em 25/06/2013, 62 das 80 estações perderam 1 ou 2 horas de chuva, e só 2 ficaram com o dia completo. Além disso, o último dia publicado de 2026 (30/11) tem a chuva ausente por construção (etapa 3, seção 5), então nenhum novembro de 2026 teria total. Com a regra rígida, de junho a novembro sobrariam:

| Como tratar a chuva | Linhas de cada evento de referência | Linhas de 2026 | Linhas da La Niña |
|---|---|---|---|
| Total do mês, mês completo (OMM) | 106 | **18** | 57 |
| **Média diária com a regra 3/5 (adotado)** | **196** | **72** | **149** |
| Sem chuva | 249 | 116 | 209 |

(Em todas as colunas, a normal é a do próprio cenário: com a regra rígida, por exemplo, ela também exige o mês completo de chuva nos 3 eventos de referência. As outras 4 variáveis seguem a regra 3/5 em todos os cenários. Numa versão anterior desta tabela, a coluna da La Niña usava a normal do cenário adotado; com ela, seriam 111 linhas com o total do mês e 163 sem chuva.)

As 18 estação-mês de 2026 com total de chuva pela regra rígida são de agosto (2), setembro (5) e outubro (11). Esse número já inclui a regra rígida aplicada também à normal; com a normal adotada (regra 3/5), 2026 teria 32 estação-mês com o mês completo de chuva. Com os dados até outubro, eram 7: outubro não tinha nenhuma, porque 31/10 era o último dia publicado e tinha a chuva ausente.

**O que foi adotado:** a chuva entra como **média por dia medido**:

> chuva_mm_dia = soma da chuva nos dias medidos ÷ número de dias medidos

- Dia medido **com chuva** entra com o valor medido; dia medido **sem chuva** entra como **0 mm**; dia **sem medição** fica de fora.
- Não é a média só dos dias com chuva: essa mediria a força de cada chuva, e não se o mês foi seco ou chuvoso.
- Com o mês completo, a média diária é o total do mês dividido pelo número de dias, então as duas medidas carregam a mesma informação.
- **Suposição:** os dias sem medição foram parecidos com os medidos. Por isso a tolerância é pequena: a mesma regra 3/5 (até 5 dias, no máximo 3 seguidos). A suposição pode falhar justamente nos dias de temporal: as falhas da rede podem coincidir com tempestades (queda de energia ou de comunicação), e então a média dos dias medidos **subestimaria** a chuva do mês.
- Esta é uma **adaptação** da regra da OMM para totais, adotada e declarada neste estudo.

A chuva diária continua exigindo as **24 horas** do dia (etapa 3, seção 4).

## 6. Normal e anomalia

### 6.1 Normal de referência

Para cada estação e cada mês do ano (janeiro a dezembro):

> normal = média do valor mensal nos **3 eventos de referência** (2013/14, 2015/16 e 2018/19)

- Exige o mês válido (as 5 variáveis) nos **3** eventos. Sem isso, a estação não tem normal para aquele mês, e aquele mês da estação não entra na base em nenhum evento.
- **2026/27 nunca entra no cálculo da normal**, para que o evento em estudo não influencie a própria referência.
- **A La Niña (2010/11) também não entra** (seção 6.3).
- **Atenção ao nome:** a OMM chama de *normal* uma média de pelo menos três décadas seguidas (as normais padrão são de 30 anos) e de *normal provisória* uma média de pelo menos 10 anos (WMO/TD-No. 341, seção III, p. 2–3). A média de 3 anos usada aqui **não** é uma normal climatológica. É uma **média de referência** dos três eventos do estudo, chamada de "normal" só por simplicidade.

### 6.2 Anomalia

> anomalia = valor do mês − normal da estação para aquele mês do ano

Exemplo real (linha conferida à mão), Porto Alegre (A801), junho de 2026:

| | Chuva (mm/dia) | Tmáx (°C) |
|---|---|---|
| Junho de 2026 | 0,83 (26 dias medidos) | 17,81 (30 dias) |
| Normal de junho | 4,59 = média de 3,52 (2013), 5,24 (2015) e 5,00 (2018) | 19,35 = média de 18,93, 20,84 e 18,27 |
| **Anomalia** | **−3,75** (junho mais seco que a referência) | **−1,54** (mais frio) |

Os valores da tabela estão arredondados. A anomalia é calculada com os valores completos (0,8308 − 4,5857 = −3,7549 → −3,75), por isso a subtração dos números arredondados pode diferir na última casa.

Segundo exemplo, da La Niña: Porto Alegre em junho de 2010 teve 6,87 mm/dia (30 dias medidos) e Tmáx média de 19,73 °C. Com a mesma normal de junho, as anomalias são **+2,28 mm/dia** e **+0,38 °C**, iguais às da tabela final.

**Consequência da normal de 3 eventos:** nos eventos de referência, as anomalias de cada estação e mês somam zero. Elas mostram como cada evento se afastou da **média dos três**, e não de um clima de longo prazo. Isso é suficiente para a pergunta do estudo, que é comparar os eventos entre si e ver de qual deles 2026 se aproxima.

### 6.3 La Niña: por que ela não entra na normal

Quando a La Niña foi incluída (etapa 1, seção 6.6), havia duas formas de tratá-la:

- **Opção A:** a normal passa a ser a média de 4 eventos (os 3 de referência e a La Niña), exigindo o mês válido nos 4.
- **Opção B (adotada):** a normal continua sendo a dos 3 eventos de referência. A La Niña é **comparada** com ela, como 2026/27.

As duas foram calculadas antes da decisão, fora do repositório, com os dados até outubro de 2026. Em 05/12/2026 a conta foi refeita com as funções do script (a mesma conta reproduz os números da decisão) e com os dados até novembro, e em 07/12/2026 de novo, depois da correção da chuva na etapa 3. Resultado em junho a novembro:

| | Opção B | Opção A |
|---|---|---|
| Linhas de cada evento de referência | 196 (56 estações) | 149 (46 estações) |
| Estações por estado na referência (RS / PR / SC) | 30 / 13 / 13 | 26 / 8 / 12 |
| Linhas de 2026/27 | **72** (29 estações) | **56** (24 estações) |
| Linhas de 2026/27 em julho | 5 | 2 |
| Linhas da La Niña | 149 | 149 |

Na opção A, toda estação-mês sem dado válido em 2010 sairia **de todos os eventos**, inclusive de 2026. Das 16 linhas de 2026 que se perderiam, 7 são de estações sem arquivo de 2010 e de 2011, Teutônia (6) e Ibirubá (1), e 9 são de meses sem dado válido em 2010: Dois Vizinhos (3), Marechal Cândido Rondon (2), Canguçu (1) e General Carneiro (1), por falhas, e São Mateus do Sul (2), fundada só em abril de 2011.

**Linha a linha, a escolha da normal não muda a diferença entre os eventos.** Numa mesma estação e mês, a anomalia de qualquer evento é "valor do evento − normal". Trocar a normal soma **o mesmo número** à anomalia de todos os eventos daquela estação e mês. Por exemplo, a diferença entre a La Niña e 2015/16 em Porto Alegre, em junho, é igual nas duas opções. Nas linhas de junho a novembro presentes nas duas opções, a anomalia mudou em média +0,44 mm/dia na chuva, +0,08 °C na Tmáx, +0,25 °C na Tmín, +0,77 pontos na umidade e −0,03 hPa na pressão (média das 652 linhas; em cada estação e mês, o deslocamento é **o mesmo em todos os eventos**) (na decisão, com junho a outubro: +0,39, +0,12, +0,18, +0,58 e −0,11).

**Mas a distância entre os centroides muda.** Cada evento tem uma composição diferente de estações e meses (2026 tem 72 linhas, cada evento de referência 196 na opção B), então o deslocamento médio de cada evento é diferente, e a opção A também tira linhas. Com as 5 anomalias padronizadas (média e desvio padrão populacional das linhas de junho a novembro de cada opção, com as anomalias arredondadas como em `base_analise.csv`), a distância euclidiana entre o centroide de 2026/27 e o de cada evento fica:

| Distância de 2026/27 a | Opção B (adotada) | Opção A | Variação |
|---|---|---|---|
| Neutro 2013/14 | 1,424 | 1,539 | +8 % |
| Fraco 2018/19 | 0,764 | 0,771 | +1 % |
| Forte 2015/16 | 1,212 | 1,400 | +16 % |
| La Niña 2010/11 | 1,884 | 2,035 | +8 % |

(809 linhas na opção B e 652 na A, nos 5 eventos. Os valores da opção B são os da etapa 6, `sensibilidade.csv`, cenário "todas as linhas".) A ordem das distâncias é a mesma nas duas opções (fraco, forte, neutro, La Niña), mas os valores mudam até cerca de 16 %. Com a base anterior à correção da etapa 3, pela mesma conta, a variação era parecida (opção B: 1,422, 0,752, 1,209 e 1,911; opção A: 1,537, 0,750, 1,385 e 2,051; no máximo +15 %, no forte).

**Decisão:** a equipe escolheu a **opção B** (02/12/2026). Com os dados de então (junho a outubro), ela mantinha 638 linhas contra 516 da opção A (24 % a mais); contando só os eventos de referência e 2026/27, 518 contra 396 (31 % a mais). Com os dados até novembro e a correção da etapa 3 (junho a novembro), são 809 contra 652 (24 % a mais) e 660 contra 503 (31 % a mais). Além disso, ela não muda nenhum valor da base já montada, e não muda a ordem das distâncias entre 2026/27 e os outros eventos (os valores mudam, como mostra a tabela acima). É também a mesma lógica já usada para 2026/27: um evento que está sendo comparado não entra na própria referência.

**Conferência depois de rodar (na inclusão da La Niña, com os dados até outubro):** as 1 322 linhas dos eventos que já existiam, as normais e as 30 estação-mês marcadas na pressão ficaram **idênticas** às da versão anterior.

### 6.4 Cuidado: os eventos de referência ficam mais "presos" ao centro

Um efeito da construção precisa ser levado em conta na leitura dos gráficos. Como a normal é a média dos 3 eventos de referência, a anomalia de cada um deles já está "descontada" em parte dele mesmo. A conta é exata: a anomalia de um evento de referência em relação à média dos **outros dois** é **1,5 vez** a anomalia usada na base.

Na teoria, se todos os anos variassem igualmente em torno de um mesmo clima, a anomalia de um evento de fora da normal (La Niña ou 2026) teria variância **2 vezes** maior que a de um evento de referência, ou seja, um espalhamento cerca de 1,4 vez maior (desvio padrão). Isso aconteceria só pela construção, sem nenhuma diferença real de clima.

Nos dados, o efeito não aparece de forma clara. Desvio padrão das anomalias de junho a novembro:

| Evento | Chuva | Tmáx | Tmín | Umidade | Pressão |
|---|---|---|---|---|---|
| La Niña 2010/11 | 2,90 | 0,79 | 1,08 | 3,26 | 0,94 |
| Neutro 2013/14 | 2,62 | 0,92 | 0,79 | 3,07 | 0,79 |
| Forte 2015/16 | 2,72 | 1,70 | 1,36 | 3,91 | 0,88 |
| Fraco 2018/19 | 2,02 | 1,18 | 0,98 | 3,53 | 0,56 |
| 2026/27 | 3,55 | 1,54 | 1,35 | 3,58 | 1,51 |

(Desvio padrão amostral das anomalias gravadas em `base_analise.csv`, seção 5.1.)

A La Niña tem espalhamento parecido com o dos eventos de referência. 2026/27 é o mais espalhado na chuva e, sobretudo, na pressão. As anomalias de pressão de 2026 são coerentes no espaço: nas 44 linhas de 2026 com pelo menos 2 vizinhas (limitação 4), a diferença para a mediana das vizinhas tem mediana de 0,5 hPa e passa de 1,5 hPa em só 3 linhas. A maior é Canguçu em novembro (−2,2 hPa). Canguçu teve a pressão marcada em junho e julho (seção 4.5); em novembro, a mediana dos desvios entre as suas 6 vizinhas foi −1,18 hPa, abaixo do limite de 2,5 hPa, e o mês ficou na base. Mas a mediana dos desvios de Canguçu cai aos poucos ao longo de 2026, sem voltar a zero: −3,0 hPa em junho, −2,12 em julho (na primeira rodada; o mês foi marcado depois que Rio Grande saiu das comparações), −1,7 em agosto e −1,18 em novembro (setembro e outubro não têm dias suficientes). O mais provável é que o sensor ainda tenha um **viés residual de cerca de −1,2 hPa** em novembro, que ficou na base porque está abaixo do limite. **Decisão da equipe (07/12/2026): manter**, porque o desvio fica abaixo do limite da conferência e afeta uma linha só. As outras 28 linhas de 2026 têm menos de 2 vizinhas e não puderam ser conferidas assim. O espalhamento maior vem de meses inteiros com pressão alta ou baixa em toda a região: a média de 2026 vai de −2,3 hPa em julho a +1,4 hPa em setembro, e dentro de cada mês o desvio padrão fica entre 0,8 e 1,3 hPa. Mesmo assim, na análise deve-se comparar **a posição e a direção** de cada grupo, e não o tamanho das nuvens de pontos (etapa 5).

## 7. Rótulos

| Coluna | Conteúdo |
|---|---|
| `classe` | la nina, neutro, fraco, forte ou "em estudo" (etapa 1). Escrito sem acento ("la nina") para evitar problemas de codificação em outros programas |
| `evento` | 2010/11, 2013/14, 2015/16, 2018/19 ou 2026/27 |
| `trimestre` | trimestre móvel **centrado** no mês: janeiro → DJF, junho → MJJ, julho → JJA, outubro → SON |
| `roni`, `oni` | valor do índice naquele trimestre (`dados_brutos/indices_enos/`) |
| `comparavel_2026` | `True` nos meses em que 2026/27 tem linhas na base (hoje, junho a novembro), em todos os eventos |

- **Novembro de 2026 está sem RONI e ONI:** o trimestre centrado em novembro (OND/2026) ainda não foi publicado (o último é SON/2026). São 23 linhas. Os índices serão preenchidos quando o script rodar com o arquivo atualizado da NOAA. Outubro de 2026 já tem os índices de SON/2026 (RONI 2,15; ONI 2,73).
- Os índices são **rótulos**: servem para colorir os pontos e validar o resultado, e **não** entram como variável na redução de dimensionalidade (seção 2).

## 8. Resultado

### 8.1 Linhas da base final

| Evento | jun | jul | ago | set | out | nov | dez | jan | fev | mar | abr | mai | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2010/11 (la nina) | 18 | 18 | 24 | 29 | 29 | 31 | 33 | 37 | 35 | 36 | 24 | 24 | 338 |
| 2013/14 (neutro) | 23 | 27 | 33 | 35 | 38 | 40 | 42 | 42 | 41 | 43 | 31 | 28 | 423 |
| 2015/16 (forte) | 23 | 27 | 33 | 35 | 38 | 40 | 42 | 42 | 41 | 43 | 31 | 28 | 423 |
| 2018/19 (fraco) | 23 | 27 | 33 | 35 | 38 | 40 | 42 | 42 | 41 | 43 | 31 | 28 | 423 |
| 2026/27 (em estudo) | 7 | 5 | 10 | 11 | 16 | 23 | — | — | — | — | — | — | 72 |

- **Total: 1 679 linhas de 70 estações** (1 341 sem a La Niña). Os três eventos de referência têm exatamente as mesmas estações em cada mês, por causa da exigência da normal.
- **Junho a novembro** (`comparavel_2026`): 196 linhas em cada evento de referência (56 estações), 149 na La Niña e 72 em 2026/27.
- **Efeito da correção da chuva na etapa 3 (07/12/2026):** saíram 10 linhas (antes eram 1 689). Castro (A819) perdeu a normal de novembro, porque novembro de 2015 ficou sem chuva válida (regra R8, pluviômetro que não registra a chuva das vizinhas), e saiu em novembro dos 3 eventos de referência e da La Niña. Foz do Iguaçu (A846) perdeu a normal de outubro (outubro de 2013, também pela R8) e saiu em outubro dos mesmos 4 eventos. Xanxerê (A858) saiu em outubro e novembro de 2010, pela R7 (pluviômetro parado). Nenhuma linha de 2026/27 mudou.
- **2026/27 tem 29 estações**: 20 no RS, 5 em SC e 4 no PR. Nos eventos de referência são 70: 35 no RS, 18 em SC e 17 no PR.
- **A La Niña tem 62 estações** no ano todo (RS 32, SC 18, PR 12) e 46 de junho a novembro (RS 26, SC 12, PR 8). Ela tem menos linhas que a referência porque 8 das 70 estações com normal ficam de fora: 3 não têm arquivo de 2010/11 (A882, A883 e A884) e 5 têm arquivo, mas nenhum mês válido nos meses em que há normal (entre elas Ventania e São Mateus do Sul, que só começaram a medir em abril de 2011). Além disso, alguns meses de 2010 tiveram falhas.
- **Estações com todos os 6 meses comparáveis na base:** 2 nos 4 eventos sem a La Niña (Teutônia e Santa Vitória do Palmar – Barra do Chuí) e 1 nos 5 eventos (Santa Vitória do Palmar – Barra do Chuí).

### 8.2 Por que tantos meses de 2026 ficaram de fora

| Situação dos 882 estação-mês de 2026/27 (147 estações × 6 meses) | Quantidade |
|---|---|
| Entraram na base | 72 |
| Mês inválido em 2026 (regra 3/5) | 120 |
| Mês válido, mas a estação não tem normal para aquele mês | 241 |
| Inválido e sem normal | 449 |

A maior parte fica de fora por **falta de histórico**: estações novas de 2026 ou que não tinham o mês válido nos 3 eventos de referência.

Na La Niña (936 estação-mês = 78 estações × 12 meses): 338 entraram, 63 tinham normal mas o mês foi inválido em 2010/11, 405 eram meses válidos de estações sem normal para o mês e 130 eram inválidos e sem normal.

### 8.3 Conferência de coerência (não é resultado da análise)

Média das anomalias de junho a novembro, só para conferir se a montagem produz números com sentido físico:

| Evento | Chuva (mm/dia) | Tmáx (°C) | Tmín (°C) | Umidade (%) | Pressão (hPa) |
|---|---|---|---|---|---|
| 2010/11 (la nina) | −1,75 | −0,34 | −0,97 | −3,04 | +0,13 |
| 2013/14 (neutro) | −0,40 | −0,25 | −0,78 | −1,74 | +0,33 |
| 2015/16 (forte) | +0,92 | +0,40 | +0,82 | +1,32 | −0,54 |
| 2018/19 (fraco) | −0,53 | −0,15 | −0,04 | +0,42 | +0,21 |
| 2026/27 | +0,28 | −0,38 | +0,05 | +3,09 | +0,11 |

(Médias das anomalias gravadas em `base_analise.csv`, seção 5.1.)

Os sinais são coerentes entre si. O El Niño forte (2015/16) foi mais chuvoso e mais quente que os outros. A La Niña ficou no lado oposto na chuva (a mais seca), na umidade (a mais seca) e na Tmín (a mais baixa). Na pressão, ela fica acima da referência (+0,13 hPa), mas abaixo do neutro e do fraco. 2026 está mais chuvoso que a referência, é o mais úmido dos cinco e tem as máximas mais baixas (quase iguais às da La Niña), combinação compatível com céu mais nublado. Com junho a outubro (antes de 05/12/2026), as médias eram outras (por exemplo, Tmáx de 2026 −1,04 °C); a inclusão de novembro mudou os números, mas não os sinais da chuva, da Tmáx e da umidade de nenhum evento. A comparação de verdade é feita na redução de dimensionalidade, depois da etapa 5.

### 8.4 Conferências feitas na tabela final

- Nenhuma linha repetida (evento, estação, ano, mês).
- Nenhuma anomalia ausente. Os únicos vazios são o RONI e o ONI de novembro de 2026 (seção 7).
- Trimestre correto em todos os meses (janeiro → DJF … dezembro → NDJ).
- Uma linha de 2026 e uma da La Niña recalculadas à mão a partir da base diária (seção 6.2): valores iguais aos da tabela.
- La Niña: nenhum RONI ou ONI vazio. O RONI das linhas vai de −1,63 a −0,52, todos na faixa de La Niña.
- Depois da inclusão da La Niña: as 1 322 linhas dos outros eventos, as normais, `mensal_completo.csv` desses eventos e a lista de estação-mês marcados na pressão são **idênticos** aos da versão anterior. Nenhuma estação teve a maior diferença de cabeçalho entre eventos alterada pelos cabeçalhos de 2010/11.
- Depois da atualização com novembro (05/12/2026), comparando com a versão anterior: as normais, `mensal_completo.csv` dos eventos 2010/11 a 2018/19 e os cabeçalhos de `estacoes.csv` são **idênticos**. Nas 1 664 linhas que já existiam, só mudaram valores de outubro de 2026 (chuva em 14 linhas e umidade em 5, pela revisão do INMET), o RONI e o ONI de outubro de 2026 (14 linhas, antes vazios) e `comparavel_2026`, que passou a incluir novembro nos outros eventos (156 linhas). Entraram 25 linhas de 2026: 23 de novembro e 2 de outubro (Erechim e General Carneiro, que passaram de 6 para 5 dias sem chuva medida porque 31/10 agora está completo).
- Depois da correção da chuva na etapa 3 (07/12/2026), comparando com a versão anterior: as 1 679 linhas que continuam na base são **idênticas** em todas as colunas; saíram as 10 linhas listadas na seção 8.1. As 423 normais que continuam são idênticas; saíram 2 (Castro em novembro e Foz do Iguaçu em outubro). Em `mensal_completo.csv` (os mesmos 4 950 estação-mês), só mudaram as faltas de chuva de 7 estação-mês, e 6 deles deixaram de ser válidos (A846 jul/2010 e out/2013, A858 out e nov/2010, A819 nov/2015 e A810 dez/2018). Só 4 desses 6 mudam a base (A846 out/2013, A858 out e nov/2010 e A819 nov/2015); Foz do Iguaçu em julho e Santa Rosa em dezembro já não tinham normal. `estacoes.csv`, `pressao_pares.csv` e `pressao_marcados.csv` são idênticos.
- O script rodado de novo numa cópia (07/12/2026) gera os 7 arquivos idênticos, byte a byte, aos do repositório.

## 9. Arquivos gerados em `dados_processados/montagem_base/`

| Arquivo | Conteúdo |
|---|---|
| `base_analise.csv` | **Tabela final** para a análise: uma linha por estação × mês × evento |
| `mensal_completo.csv` | Todos os meses de todas as estações (válidos ou não), com valores, faltas, maior sequência de faltas, RONI e ONI |
| `normais_referencia.csv` | Normal de cada estação e mês do ano |
| `estacoes.csv` | Cabeçalho de cada estação em cada evento, e as maiores diferenças de posição e altitude entre eventos |
| `pressao_pares.csv` | Todos os pares estação × vizinha × mês avaliados na conferência da pressão |
| `pressao_marcados.csv` | Estação-mês marcados na conferência da pressão e o que foi removido |
| `relatorio_montagem.md` | Contagens geradas automaticamente |

### Colunas de `base_analise.csv`

| Coluna | Papel na análise | Significado |
|---|---|---|
| `classe`, `evento` | rótulo | classe e evento (etapa 1) |
| `codigo`, `estacao`, `uf`, `latitude`, `longitude`, `altitude` | identificação | estação. Os metadados são os do cabeçalho mais recente |
| `ano`, `mes` | identificação | mês da linha |
| `trimestre`, `roni`, `oni` | rótulo | índice do ENOS no trimestre centrado no mês |
| `comparavel_2026` | filtro | `True` nos meses em que 2026/27 tem linhas na base (hoje, junho a novembro) |
| `anom_chuva_mm_dia` | **variável** | anomalia da chuva média diária (mm/dia) |
| `anom_tmax_c` | **variável** | anomalia da média das máximas (°C) |
| `anom_tmin_c` | **variável** | anomalia da média das mínimas (°C) |
| `anom_ur_pct` | **variável** | anomalia da umidade relativa média (pontos percentuais) |
| `anom_pressao_hpa` | **variável** | anomalia da pressão média ao nível da estação (hPa) |

**Só as 5 colunas `anom_*` entram na redução de dimensionalidade.** As demais servem para identificar, filtrar e colorir os pontos.

## 10. Como reproduzir

```
python scripts/montagem_base.py
```

As bibliotecas e versões necessárias estão em `requirements.txt`, na raiz do repositório. Lê `dados_processados/limpeza/base_diaria_limpa.csv` e `dados_brutos/indices_enos/`, e reescreve tudo em `dados_processados/montagem_base/`. Leva menos de 1 minuto (de 15 a 45 segundos nas rodadas feitas); a conferência da pressão é a parte mais demorada. Todos os limites (regra 3/5, raio e limite da pressão, janelas) estão no topo do script.

**Inclusão da La Niña (02/12/2026):** no script, a janela `2010/11` foi acrescentada a `JANELAS`, a classe "la nina" a `CLASSE`, e o evento foi registrado como `CONTRASTE`, fora de `REFERENCIA` (que define a normal). O relatório automático passou a mostrar também os motivos de entrada ou saída dos meses da La Niña e a distribuição dos desvios de pressão separada por evento.

**Atualização com novembro de 2026 (05/12/2026):** os arquivos de 2026 do INMET passaram a ir até 30/11/2026, e o INMET revisou dados de julho a outubro de 2026 em 18 estações (etapa 2). O RONI e o ONI passaram a ir até SON/2026. O script não mudou; foi rodado de novo depois de `scripts/limpeza.py`. Resultado: 4 950 estação-mês (antes 4 803), 3 337 válidos (antes 3 255), 425 normais (iguais) e 1 689 linhas na base (antes 1 664). Os meses comparáveis com 2026/27 passaram de junho–outubro para junho–novembro, e o último dia publicado, com a chuva ausente por construção, passou a ser 30/11/2026. As marcações da pressão passaram de 41 para 47 (seção 4.5). O que mudou nas linhas que já existiam está na seção 8.4.

**Correção da chuva na etapa 3 (07/12/2026):** depois de uma revisão independente, o controle de qualidade da chuva em `scripts/limpeza.py` foi corrigido (regra R7 aplicada de forma repetida e nova regra R8, que retira o mês de chuva de pluviômetros que não registram a chuva das vizinhas; ver a documentação da etapa 3). O script desta etapa não mudou; foi rodado de novo depois da limpeza. Resultado: 4 950 estação-mês (iguais), 3 331 válidos (antes 3 337), 423 normais (antes 425) e 1 679 linhas na base (antes 1 689). Saíram Castro em novembro e Foz do Iguaçu em outubro, em todos os eventos menos 2026/27, e Xanxerê em outubro e novembro de 2010 (seção 8.1). A conferência da pressão não mudou.

Resumo esperado na tela, com os dados atuais:

```
4950 estação-mês | 3331 válidos | 423 normais | 1679 linhas na base de análise -> ...
```

**Quando o INMET publicar dezembro de 2026 em diante**, basta colocar os novos arquivos em `dados_brutos/2026/`, rodar `scripts/limpeza.py` e depois `scripts/montagem_base.py`. A janela de 2026/27 se estende sozinha até o último mês publicado. O mesmo vale para o arquivo atualizado do RONI e do ONI.

## 11. Pontos levados para as próximas etapas

Os pontos 1 a 4 e 6 foram atendidos na etapa 5, de limpeza para o ReduzLab (`docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md`).

1. Usar **só as 5 colunas `anom_*`** como variáveis. Os rótulos servem para colorir e validar.
2. **Padronizar as variáveis** antes da redução de dimensionalidade. As escalas são diferentes (a umidade varia ±16 pontos e a pressão ±4 hPa), e sem padronização a umidade e a chuva dominariam.
3. Para comparar com 2026/27, usar **os meses em que ele tem dados** (`comparavel_2026 = True`).
4. Considerar uma versão da análise só com as **mesmas estações** de 2026/27 nos eventos de referência. Hoje 2026 está concentrado no RS (20 de 29 estações), enquanto a referência se divide entre RS, SC e PR.
5. Rodar de novo as etapas 3 e 4 quando houver dados novos de 2026 e do RONI.
6. Incluir a **La Niña** nas entradas do ReduzLab como uma quinta classe, e comparar a **posição e a direção** dos grupos, e não o tamanho das nuvens (seção 6.4).

## 12. Limitações

1. **A normal tem só 3 anos**, e não 30. As anomalias medem o afastamento em relação à média dos três eventos, não ao clima de longo prazo (seção 6).
2. **2026/27 tem poucas linhas** (72) e está concentrado no RS. As linhas também se distribuem de forma desigual entre os meses: outubro e novembro somam 39 das 72 (54 %), contra 78 de 196 (40 %) em cada evento de referência e 60 de 149 (40 %) na La Niña, e julho tem só 5 linhas (27 em cada evento de referência). O centroide de 2026 pesa mais a primavera que o dos outros eventos. O resultado para 2026 deve ser lido com isso em mente e revisto quando o INMET publicar os próximos meses.
3. **A chuva é média diária**, uma adaptação da regra da OMM para totais, que supõe que os dias sem medição (até 5) foram parecidos com os medidos (seção 5.2).
4. **A conferência espacial que remove dados foi feita só para a pressão**, a variável mais estável no espaço e a que revelou os defeitos. Nas outras variáveis foi feita só uma verificação, sem remover nada: a diferença entre a anomalia de cada estação e a mediana das anomalias das vizinhas (até 150 km, pelo menos 2 vizinhas, mesmo evento e mês), nas linhas da base final:

   | | Chuva (mm/dia) | Tmáx (°C) | Tmín (°C) | Umidade (pontos) | Pressão (hPa) |
   |---|---|---|---|---|---|
   | Eventos de 2013 a 2026: maior valor | 8,6 | 1,5 | 2,2 | 10,15 | 2,2 |
   | Eventos de 2013 a 2026: 99 % abaixo de | 4,8 | 1,1 | 1,1 | 4,1 | 1,0 |
   | La Niña: maior valor | 7,7 | 2,3 | 1,4 | 10,1 | 1,2 |
   | La Niña: 99 % abaixo de | 5,7 | 1,4 | 1,1 | 6,0 | 0,9 |

   (Valores absolutos; 1 112 linhas dos eventos de 2013 a 2026 e 253 da La Niña com pelo menos 2 vizinhas. Antes da correção da chuva na etapa 3, eram 1 124 e 260 linhas, e mudavam só a chuva, 5,0 e 6,3 no percentil 99, e a Tmín da La Niña, 1,5 no maior valor.)

   Com os dados até outubro de 2026, os maiores valores dos outros eventos eram 7,0 mm/dia na chuva, 8,8 pontos na umidade e 1,8 hPa na pressão. Com novembro, os maiores valores dessas três variáveis são todos de 2026, e foram olhados um a um:

   - **Passo Fundo, novembro de 2026** (chuva 8,6 mm/dia acima das vizinhas). Passo Fundo somou 426 mm em 29 dias medidos. Ibirubá, a 84 km, também teve muita chuva (346 mm), nos mesmos dias: 146 e 107 mm em 04/11, 64 e 88 mm em 20/11, 57 e 103 mm em 24/11. As outras vizinhas tiveram menos (Erechim 205 mm em 26 dias medidos, Frederico Westphalen 212 mm em 28, Teutônia 149 mm em 29). A chuva forte é confirmada por uma vizinha; o mês foi **mantido**.
   - **Santo Augusto, outubro de 2026** (umidade 10,15 pontos acima das vizinhas; anomalia de +15,1 pontos). O valor já existia antes da atualização (+15,2); a diferença para as vizinhas cresceu porque Erechim entrou na base nesse mês. A umidade mensal de Santo Augusto menos a de Frederico Westphalen (62 km), de junho a novembro, só nos meses válidos nas duas estações, foi de −9,1 a −12,4 pontos em 2010, −11,7 a −18,1 em 2013, −7,9 a −13,3 em 2015, −5,8 a −9,7 em 2018 e −0,5 a −4,8 em 2026. Comparada com a mediana de todas as vizinhas a até 150 km (meses válidos do ano todo), a umidade de Santo Augusto fica em média −11,9 pontos em 2010/11, −14,2 em 2013/14, −13,9 em 2015/16, −8,6 em 2018/19 e −2,2 em 2026/27. Frederico Westphalen, na mesma conta, fica entre −0,9 e +0,9 em todos os eventos: o defeito é de Santo Augusto, e não da vizinha. O desvio não é constante: há um **degrau já entre 2015 e 2018, dentro do período da normal**, e outro até 2026, o que indica troca ou ajuste do sensor de umidade, e não o clima. Pelo critério da OMM (WMO/TD-No. 341, 1989, seção IV.2, p. 3, mudanças de instrumento e de calibração como causas não climáticas), a **série de umidade de Santo Augusto (A805) não é homogênea**. Com isso, a normal de umidade de A805 mistura regimes diferentes, e a anomalia de umidade da estação fica afetada em **todas** as temporadas (3 linhas em cada evento de referência e na La Niña, 1 em 2026/27), e não só em 2026. **Decisão da equipe (07/12/2026): manter a estação**, com a umidade. A regra do estudo só remove com prova de defeito no próprio mês, e a sensibilidade mostra que tirar a estação não muda a resposta. A etapa 6 já mede o efeito: no cenário "sem a estação A805" de `dados_processados/distancia_centroides/sensibilidade.csv`, as distâncias de 2026/27 mudam pouco (neutro 1,387, fraco 0,727, forte 1,185 e La Niña 1,855, contra 1,424, 0,764, 1,212 e 1,884 com todas as linhas) e a ordem não muda.
   - **Canguçu, novembro de 2026** (pressão 2,2 hPa abaixo das vizinhas). Ver seção 6.4: a estação teve a pressão marcada em junho e julho, e em novembro ficou abaixo do limite da conferência (mediana −1,18 hPa entre 6 vizinhas). Como o desvio vem caindo aos poucos desde junho, o provável é um viés residual de cerca de −1,2 hPa, que ficou na base; a equipe decidiu mantê-lo (07/12/2026), pelo mesmo motivo.

   Na La Niña, com os dados até outubro, três casos passavam do maior valor dos outros eventos. Com os novos maiores valores, só os dois de Tmáx (Torres e São Gabriel) continuam acima. Os três foram olhados um a um:

   - **Torres, março de 2011** (Tmáx 2,28 °C abaixo e umidade 10,1 pontos acima das vizinhas). Torres fica no litoral, e duas das suas três vizinhas nesse mês (São Joaquim e Canela) ficam na serra, onde o tempo pode ser bem diferente. A umidade de Torres fica acima da das vizinhas em todos os 8 meses da La Niña em que ela é comparada (até +10,1 pontos), o que combina com o litoral. A Tmáx destoa só em março; nos outros meses fica entre −0,6 e +0,9 °C. No mesmo mês, a Tmín (+0,01 °C) e a pressão (+0,6 hPa) concordam com as vizinhas. Não há prova de defeito, e março não entra na comparação com 2026.
   - **Xanxerê, setembro de 2010** (chuva 7,7 mm/dia abaixo das vizinhas). Xanxerê somou 19,6 mm, com 30 dias medidos e 14 dias com chuva registrada. As 4 vizinhas usadas na conta (as que estão na base nesse mês) ficam ao sul, a sudoeste e a noroeste (Dionísio Cerqueira), e todas tiveram muita chuva: Erechim 195 mm, Frederico Westphalen 225 mm, Dionísio Cerqueira 124 mm e Passo Fundo 233 mm. Na base diária, estações ao norte, a leste e a nordeste, que não entram na base nesse mês, também tiveram pouca chuva: Novo Horizonte (norte) 62 mm, Caçador (leste) 41 mm, e General Carneiro (nordeste) 18 mm em 22 dias medidos. Os dados indicam chuva muito desigual na região nesse mês, e Xanxerê fica entre estações secas e chuvosas. Mas 19,6 mm em 14 dias com chuva é muito pouco por dia, e **não dá para descartar** um pluviômetro que registrava menos do que caía. Como as regras do estudo só removem com evidência de defeito (etapa 3), o mês foi **mantido**. Setembro entra na comparação com 2026, então este é **um** dos 149 pontos da La Niña de junho a novembro. (Outubro e novembro de 2010 de Xanxerê saíram da base na correção da chuva da etapa 3, pela R7; setembro não foi afetado.)
   - **São Gabriel, abril de 2011** (Tmáx 1,49 °C acima das vizinhas). É praticamente igual ao maior valor dos outros eventos (1,46 °C).

   Estações com só uma vizinha a até 150 km ficam fora desta verificação, como na da pressão (limitação 6). O maior caso delas é Morretes, no litoral do Paraná, em março de 2011, com chuva 17,2 mm/dia acima da única vizinha. Março não entra na comparação com 2026.

   *Nota de método:* numa versão anterior deste documento, esta limitação citava 2,1 °C como maior valor de Tmáx. Esse número vinha de uma conta que aceitava comparar com **uma só** vizinha (com essa regra, o maior valor é 2,13 °C). A conta foi refeita com pelo menos 2 vizinhas, o mesmo mínimo da conferência da pressão (seção 4.3).
5. **A mudança de lugar só é detectada quando a pressão muda.** Uma estação que mudou sem mudar de altitude não é detectada.
6. Estações com **menos de 2 vizinhas** não passam pela conferência da pressão.
7. **A La Niña é de 2010/11, antes do período da normal (2013 a 2019), e 2026 vem depois.** Mudanças lentas ao longo do tempo, como aquecimento ou troca de sensores, podem fazer 2010 parecer mais frio e 2026 mais quente sem relação com o ENOS. Nos dados não há sinal de que isso domine: de junho a novembro, a Tmáx da La Niña (−0,34 °C) fica perto da do neutro (−0,25 °C), e 2026 está **mais frio** que a referência (−0,38 °C). O caso de Santo Augusto (limitação 4) mostra que trocas de sensor existem, ao menos na umidade, e que podem acontecer também dentro do período da normal (entre 2015 e 2018), afetando as anomalias de todas as temporadas. Mesmo assim, a comparação entre anos distantes deve ser lida com cuidado, principalmente na umidade: a anomalia média de umidade cresce quase na ordem dos anos (de 2010 a 2026), o que é compatível tanto com o clima quanto com deriva ou troca de sensores, e os dados não permitem separar as duas explicações (etapa 6, seção 8.4).
8. **Os eventos fora da normal (La Niña e 2026) podem parecer mais espalhados só pela construção** (seção 6.4).

## 13. Referências

Cópias dos documentos, origem exata e trechos usados: `docs/referencias/` (uma pasta por referência, com um `FONTE.md`).

- WORLD METEOROLOGICAL ORGANIZATION (WMO). *Calculation of Monthly and Annual 30-Year Standard Normals*. Geneva: WMO, 1989. (WCDP-No. 10; WMO-TD/No. 341). Disponível em: <https://posmet.ufv.br/wp-content/uploads/2017/04/MET-481-WMO-341.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/WMO_1989_TD341_Normais_Mensais/`.
- ANDRADE, B. C. de; MIRANDA, P.; SIQUEIRA, V.; FAN, F.; PAIVA, R.; RUHOFF, A.; WARREN, M. Metodologia de controle e garantia de qualidade de dados meteorológicos medidos observados com foco no cálculo da evapotranspiração de referência. In: SIMPÓSIO BRASILEIRO DE RECURSOS HÍDRICOS, 26., 2025, Vitória. *Anais* [...]. [S.l.]: ABRHidro, 2025. ISSN 2318-0358. Disponível em: <https://files.abrhidro.org.br/Eventos/Trabalhos/248/XXVI-SBRH0441-1-20250623-153126.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/Andrade_et_al_2025_Controle_Qualidade_INMET/`.
- NOAA/CPC. *RONI.ascii.txt* e *oni.ascii.txt*. Acesso em: 05 dez. 2026. Ver `dados_brutos/FONTES.md`.
