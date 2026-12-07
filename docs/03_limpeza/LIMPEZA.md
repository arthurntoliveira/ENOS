# Etapa 3 — Limpeza

> Transforma os dados **horários** brutos do INMET em uma **base diária confiável**, removendo só o que é erro comprovado.
> Os arquivos de `dados_brutos/` continuam intocados: a limpeza lê de lá e grava em `dados_processados/limpeza/`.
> Script: `scripts/limpeza.py`. Contagens geradas por ele: `dados_processados/limpeza/relatorio_limpeza.md`.

---

## 1. Princípio: remover pouco e com prova

A regra mais importante desta etapa é **não confundir "ausente" ou "incomum" com "errado"**.

| Situação | Parece erro? | É erro? | O que foi feito |
|---|---|---|---|
| Célula vazia ou `-9999` | — | Não: é a forma do INMET dizer "sem medição" | Lido como **ausente**. Nada é removido nem preenchido |
| Umidade em 96–100 % por vários dias | Valor parado | Não: neblina ou chuva contínua (ex.: Morro da Igreja, a cerca de 1 800 m de altitude) | **Mantido** |
| Chuva 0,0 por semanas | Valor parado | Normalmente não: estiagem (ex.: norte do PR no inverno) | **Mantido**, salvo prova de pluviômetro parado (regras R7 e R8) |
| Queda de 9 °C em uma hora numa tarde de verão | Salto | Não: chegada de frente de tempestade | **Mantido** |
| Tmín = 0,0 °C numa madrugada de julho | Zero suspeito | Não: frio real | **Mantido** |
| Tmáx de 40 °C, umidade de 7 % | Extremo | Não: dentro do que já foi medido na região | **Mantido** |

Por isso:

1. **Nenhum valor é inventado.** Não há interpolação nem preenchimento de falhas.
2. **Um valor reprovado vira ausente**, e **cada valor removido fica registrado** (`valores_removidos.csv`) com estação, hora, valor original e regra. Qualquer remoção pode ser auditada e desfeita.
3. As regras foram definidas **depois** de olhar os dados (seção 2), com limites tirados da literatura (seção 10) quando ela os dá, ou escolhidos pelo estudo (R3, R4, R5 e parte da R6, da R7 e da R8; seção 3), e conferidos em exemplos reais.

## 2. Diagnóstico feito antes de definir as regras

Antes de qualquer regra, os registros horários dos 667 arquivos de 2013 a 2026 foram examinados com scripts **somente de leitura**, fora do repositório. Os 1 337 136 registros dos 154 arquivos da La Niña (2010 e 2011), incluída depois, passaram pelo mesmo exame em 02/12/2026, antes de entrarem na limpeza. Os 147 arquivos de 2026 trocados em 05/12/2026 pela versão até 30/11/2026 (seção 7) também passaram por ele. As regras **não foram mudadas** por causa de nenhuma dessas inclusões. Os números abaixo já usam os arquivos atuais: 5 650 392 registros nos arquivos de 2013 a 2026.

| Pergunta | Resposta |
|---|---|
| Como o ausente aparece? | Só como **célula vazia** (2019 em diante) ou **`-9999`** (2010–2018). Nenhum outro código, texto ou número sentinela |
| A falta de dados depende da hora (noite/dia)? | **Não**, nas variáveis do estudo. A fração ausente fica entre ~11 % e 17 % em todas as horas UTC nos arquivos de 2013 a 2026, e entre 4 % e 9 % nos da La Niña, quase uniforme. A radiação, que tem padrão noturno, **não é usada** neste estudo |
| Há valores fora dos limites físicos (R1)? | **Não.** 2013 a 2026: chuva 0–94,4 mm/h; pressão 807–1 048 hPa; temperaturas −8,2 a 44,7 °C; umidade 7–100 %. La Niña: chuva 0–85,8 mm/h; pressão 804–1 038 hPa; temperaturas −9,6 a 44,9 °C; umidade 10–100 %. Os extremos de temperatura da La Niña são leituras erráticas de uma estação, que não chegam à base (seção 3, "Verificado") |
| Há meses duplicados (mesmos valores copiados em outro mês)? | **Não**, nem nos arquivos de 2013 a 2026 nem nos da La Niña (teste de Durre et al., 2010, usado por Andrade et al., 2025, p. 2) |
| Há incoerências na mesma hora? | 1 caso de Tmín > Tmáx; poucos picos de 1 hora que vão e voltam; zeros isolados no meio de valores altos |
| Há sensores travados? | Sim, quase todos em **2026**: temperatura, pressão e umidade param **juntas** por 6 a 23 h, em geral até 00 UTC (falha de registro, não clima) |
| Há pluviômetros parados? | Sim: estações com chuva 0,0 por semanas enquanto **todas** as vizinhas registram dezenas ou centenas de mm |

**Revisão de 07/12/2026.** Uma revisão independente da limpeza achou dois problemas na chuva, que este diagnóstico não tinha pegado: uma estação parada podia ser mantida porque a vizinha usada na comparação também estava parada, e alguns pluviômetros com defeito não formam uma sequência contínua de zeros. Por isso a R7 passou a ser recalculada sem os trechos já removidos das vizinhas, e entrou a regra R8 (seção 3). As outras regras não mudaram.

## 3. Regras de controle de qualidade (dados horários)

As regras são aplicadas nesta ordem. Os números são de toda a base lida (821 arquivos, inclusive horas fora da janela dos eventos).

| Regra | O que detecta | Critério | Variáveis | Removidos |
|---|---|---|---|---|
| **R1** Faixa física | Valor impossível | Temperatura fora de −80 a 60 °C; umidade fora de 0–100 %; pressão fora de 500–1 100 hPa; chuva negativa | todas | 0 |
| **R2** Coerência na hora | Contradição entre sensores | Tmín > Tmáx na mesma hora: remove os dois | tmax, tmin | 1 + 1 |
| **R3** Pico isolado | Leitura espúria de 1 a 3 h | Bloco de 1 a 3 h em que cada valor se afasta mais de 10 °C (temperatura) ou 10 hPa (pressão) **das duas horas que cercam o bloco**, todos no mesmo sentido, e essas duas horas concordam entre si (diferença < 3 °C ou < 2 hPa) | tmax, tmin, pressão | 12 + 16 + 138 |
| **R4** Zero falso | Sensor registrando 0,0 no lugar do valor | Bloco de 1 a 3 h com exatamente 0,0 °C, com as duas horas vizinhas a mais de 5 °C de zero e do mesmo sinal (ex.: 6,3 → **0,0** → 5,8) | tmax, tmin | 0 + 5 |
| **R5** Congelamento simultâneo | Registrador travado | Temperatura do ar (bulbo seco), pressão **e** umidade repetem exatamente o mesmo valor **ao mesmo tempo** por 6 h ou mais (a hora é removida quando cai, nas três, dentro de uma sequência de ≥ 6 h de valor idêntico) | tmax, tmin, pressão, umidade | 158 + 158 + 360 + 360 |
| **R6** Valor repetido | Sensor travado | Mesmo valor por ≥ 12 h seguidas (Tmáx, Tmín, pressão). Umidade: ≥ 24 h seguidas **e abaixo de 95 %** | tmax, tmin, pressão, umidade | 25 + 86 + 132 + 793 |
| **R7** Pluviômetro parado | Chuva 0,0 falsa | Chuva 0,0 por ≥ 15 dias seguidos **e** todas as estações vizinhas (até 75 km, com ≥ 90 % de dados no período) somam ≥ 50 mm nesse mesmo período. Horas que a R7 ou a R8 removem de uma vizinha não contam como dado dela | chuva | 24 612 (34 sequências) |
| **R8** Chuva das vizinhas não registrada | Pluviômetro que não registra a chuva, mas sem formar sequência contínua de zeros | No mês, "dia de chuva generalizada" = dia em que **todas** as vizinhas (até 75 km) com o dia completo (24 h) têm ≥ 10 mm. Se houver ≥ 3 desses dias, a estação tiver < 1 mm em **todos** eles e a menor chuva entre as vizinhas, dia a dia, somar ≥ 50 mm nesses dias, a chuva da estação no mês inteiro é removida | chuva | 5 620 (8 meses) |

A R7 e a R8 são aplicadas por último e juntas: as duas comparam a estação com as vizinhas, e o que uma delas remove de uma estação deixa de servir de comparação para as vizinhas. Por isso as duas são recalculadas, sem esses trechos, até nada mudar.

Removidos por pasta (valores horários; contagem também em `relatorio_limpeza.md`):

| Regra | la_nina | neutro | forte | fraco | 2026 |
|---|---|---|---|---|---|
| R2 | 0 | 0 | 0 | 0 | 2 |
| R3 | 2 | 3 | 0 | 3 | 158 |
| R4 | 0 | 4 | 0 | 0 | 1 |
| R5 | 0 | 0 | 0 | 0 | 1 036 |
| R6 | 252 | 282 | 163 | 114 | 225 |
| R7 | 13 048 | 4 964 | 3 925 | 2 217 | 458 |
| R8 | 1 488 | 744 | 2 648 | 740 | 0 |

**Revisão de 07/12/2026:** a R7 passou a ser recalculada sem os trechos já removidos das vizinhas, e entrou a R8 (seção "Por que cada limite"). A R7 subiu na La Niña (de 11 995 para 13 048 horas: Xanxerê, out–nov/2010) e no neutro (de 4 553 para 4 964: Santo Augusto, dez/2014); nas outras pastas ficou igual. A R8 removeu 5 620 horas, em 8 meses. As outras regras não mudaram.

**Atualização de 05/12/2026:** só a coluna de 2026 mudou (antes: R3 138, R5 944, R7 2 791). A R5 subiu por causa de 4 blocos novos em novembro. A R3 ganhou 30 horas em novembro; em set–out, com os dados revisados, 4 horas passaram a ser removidas e 14 deixaram de ser. A R7 caiu porque o INMET, ao revisar jul–out/2026, apagou toda a chuva de Castro (A819) de 08/08 a 31/10 e a de Japira (A871) de julho a outubro. Com isso, sumiram os trechos de chuva zero dessas duas estações que a R7 removia (2 333 horas). Detalhes na seção 7.

A La Niña tem mais chuva removida pela R7 que os outros eventos porque **7 estações** ficaram com o pluviômetro parado por longos períodos, quase todos em 2010 (seção "Por que cada limite", R7). Mais da metade dessas horas (6 757 de 13 048) cai em dias **fora** da janela jun/2010–mai/2011 e nem entra na base.

### Por que cada limite

Quando um limite vem da literatura, a fonte é citada com a página. Quando não há fonte (R3, R4, R5 e parte da R6, da R7 e da R8), o limite é uma **escolha deste estudo**, justificada pelo diagnóstico da seção 2 e por exemplos reais.

- **R1:** limites de plausibilidade da OMM para estações automáticas (Zahumenský, 2004, p. 6). Nenhum valor da base passou deles (a umidade chega a 100 %, o próprio limite; as outras variáveis ficam longe): a regra existe para garantir, não para remover.
- **R2:** impossibilidade física. A OMM recomenda testes de consistência interna entre variáveis (Zahumenský, 2004, p. 7–8), e Andrade et al. (2025, p. 5–6, Tabela 6) marcam Tmáx < Tmín no mesmo dia.
- **R3:** saltos reais de 9–10 °C acontecem (frentes de tempestade), mas a temperatura **não volta** ao valor anterior na hora seguinte. O pico que "vai e volta" em 1 a 3 h, com as horas vizinhas concordando entre si, é leitura espúria. A umidade **não** passa por esta regra, porque chuva forte pode fazer a umidade subir e descer muito rápido.
- **R4:** o diagnóstico mostrou zeros exatos isolados no meio de valores de 6 a 20 °C. Zeros com vizinhos perto de 0 °C (madrugadas de inverno) **não** são tocados.
- **R5:** três sensores independentes não ficam idênticos por 6 horas ao mesmo tempo. Os 35 blocos encontrados (de 6 a 23 h) são todos de 2026, e a maioria (24) termina exatamente às 00 UTC, o que sugere falha no registro do dia. A chuva desses blocos foi **mantida**: o pluviômetro continuou registrando chuva (até 37 mm em um bloco), então funcionava.
- **R6:** Andrade et al. (2025, p. 3–4, Tabela 2) verificaram, em inspeção visual dos dados do INMET, que a temperatura do ar pode repetir o mesmo valor por até 12 h, e usam 12 h como limite para a temperatura e 24 h para o ponto de orvalho e o vento. Este estudo aplica **12 h à Tmáx, à Tmín e à pressão** e **24 h à umidade relativa**. A pressão e a umidade relativa não estão no trabalho de Andrade et al.: os limites delas são uma **adaptação** deste estudo, por analogia com a temperatura e com o ponto de orvalho. Na umidade, só se remove a repetição **abaixo de 95 %**, porque de 95 % a 100 % (neblina, chuva) longas repetições são naturais. O limite é aplicado **a partir de** 12 h (ou 24 h): uma sequência com exatamente 12 h já é removida. Andrade et al. marcam só as repetições **maiores** que o limite, então este estudo é um pouco mais restritivo: 168 dos 1 036 valores removidos pela R6 vêm de sequências com exatamente 12 h (ou 24 h na umidade). Exemplo removido: Torres (RS), umidade em 92 % por 31 h seguidas em set/2015.
- **R7:** sequências longas de zero só são removidas quando **toda** a vizinhança comprova chuva. Foram avaliadas 413 sequências de ≥ 15 dias (298 nos arquivos de 2013 a 2026 e 115 nos da La Niña). **379 foram mantidas** (estiagem real ou falta de vizinha para comparar) e 34 removidas (20 e 14, respectivamente). As 14 da La Niña são de 7 estações: Clevelândia, Japira, Foz do Iguaçu, Ivaí (PR), Caçador, Rio do Campo e Xanxerê (SC). Como esses arquivos cobrem um ano de La Niña, foi preciso garantir que nenhuma estiagem real fosse removida. Das 14 sequências, só 5 caem, total ou parcialmente, na janela jun/2010–mai/2011; 8 são do início de 2010, ainda na fase final do El Niño de 2009/10, e 1 é de out–nov/2011. Em todas as 14, **todas** as vizinhas com dados registraram chuva no mesmo período: a vizinha que menos choveu somou entre 54 e 351 mm, conforme a sequência. Uma estiagem real atingiria também as vizinhas. O raio de 75 km é o mesmo usado por Andrade et al. (2025, p. 7) para comparar estações vizinhas, mas o número mínimo de vizinhas **não** é o deles (ver abaixo, "Desvio em relação a Andrade et al."). Os limites de 15 dias e 50 mm são escolhas deste estudo: são longos e altos o bastante para que uma estiagem real não seja confundida com defeito. Exemplos removidos: Soledade (RS), 19 dias de zero em set/2026 enquanto as 6 vizinhas somaram de 198 a 265 mm cada (é a única sequência removida em 2026 desde a atualização de 05/12/2026; seção 7); Clevelândia (PR), 112 dias de zero de agosto a novembro de 2010 enquanto Novo Horizonte (A816, SC), a única vizinha que conta nesse período, somou 351 mm. A lista completa de sequências avaliadas, com a chuva de cada vizinha e a decisão, está em `chuva_sequencias_zero_avaliadas.csv`.
- **R7 recalculada (revisão de 07/12/2026):** uma vizinha só serve de prova se o pluviômetro dela estiver funcionando. Antes, uma vizinha também parada (com 0,0 mm) bastava para manter a sequência, porque a regra exige chuva em **todas** as vizinhas. Exemplo: Xanxerê (A858, SC) ficou 43,9 dias com 0,0 mm, de 06/10 a 19/11/2010, enquanto Novo Horizonte (A816) somou 240,0 mm. Ela era mantida porque a outra vizinha, Clevelândia (A876), somou 0,0 mm, mas a própria R7 removia a chuva de Clevelândia de 04/08 a 24/11/2010 (exemplo acima). Agora as horas que a R7 ou a R8 removem de uma estação deixam de contar como dado dela quando ela serve de vizinha (com isso, ela pode cair abaixo dos 90 % de dados no período e sair da comparação). A R7 e a R8 são recalculadas até nada mudar. Com isso, passaram a ser removidas a sequência de Xanxerê e a de Santo Augusto (A805, RS), 17,1 dias de zero em dez/2014, cuja vizinha Frederico Westphalen (A854) estava parada em parte do mesmo período (sequência removida a partir de 21/12/2014). A de Santo Augusto fica fora da janela do evento neutro.
- **R8:** alguns pluviômetros com defeito **não** formam uma sequência contínua de zeros, porque horas ausentes ou um gotejamento de 0,2 mm interrompem a sequência, e por isso escapam da R7. Exemplos: Castro (A819, PR), nov/2015: 0,4 mm no mês (701 horas com dado), enquanto Ventania (A872), a única vizinha a até 75 km, somou 289,8 mm; Castro teve < 1 mm em todos os 12 dias de chuva generalizada do mês, em que Ventania somou 245,0 mm. Foz do Iguaçu (A846, PR), out/2013: 13,6 mm no mês, com 64 horas de exatamente 0,2 mm; nos dias 16, 21, 24 e 26/10, Planalto (A855, PR), a única vizinha a até 75 km, teve 49,8, 21,6, 35,2 e 18,2 mm, e Foz, 0,8, 0,6, 0,4 e 0,0 mm. A R8 compara dias completos (24 h): a estação usa os próprios dados (sem a R8), e as vizinhas, os dados já filtrados pela R7 e pela R8. Vizinha sem o dia completo é ignorada naquele dia. Quando a regra se aplica, **a chuva do mês inteiro** da estação é removida, porque não dá para saber em que horas o pluviômetro funcionou.
  - *Por que esses limites.* O raio de 75 km e os 50 mm são os mesmos da R7. Os limites de 10 mm (dia de chuva generalizada), 1 mm (estação seca) e 3 dias são escolhas deste estudo. Diagnóstico com os dados atuais (todas as horas dos 821 arquivos, já com a R7 e antes da R8): em 18 008 dias-estação de chuva generalizada, a estação ficou com < 1 mm em 1 226 (6,8 %). Uma estação que funciona fica seca num dia desses de vez em quando (chuva convectiva, que cai em manchas). Se esses dias fossem independentes, ficar seca em 3 deles no mesmo mês teria probabilidade da ordem de 0,068³ ≈ 3·10⁻⁴. Eles **não** são totalmente independentes (a mesma estação, o mesmo mês, às vezes o mesmo sistema de chuva), então a chance real é maior que essa. Por isso a regra exige também que a estação fique seca em **todos** os dias de chuva generalizada do mês, e que a menor chuva entre as vizinhas, dia a dia, some ≥ 50 mm nesses dias.
  - *Resultado.* Foram avaliados 665 estação-mês (com ≥ 3 dias de chuva generalizada e a estação seca em pelo menos um deles; lista em `chuva_meses_avaliados.csv`). **8 foram removidos** (5 620 valores horários). Dos 657 mantidos, 91 tiveram ≥ 3 dias secos, mas não todos; só 1 teve todos secos e foi mantido pelo limite de 50 mm (Frederico Westphalen, fev/2014: 3 dias, 34,0 mm somando a menor chuva entre as vizinhas, dia a dia). Os 8 meses removidos:

    | Estação | Mês | Dias de chuva generalizada (todos com < 1 mm na estação) | Vizinha mais seca nesses dias (mm) | Na janela? |
    |---|---|---|---|---|
    | Foz do Iguaçu (A846, PR) | jul/2010 | 4 | 75,6 | sim, La Niña |
    | Foz do Iguaçu (A846, PR) | out/2013 | 5 | 138,8 | sim, neutro |
    | Castro (A819, PR) | nov/2015 | 12 | 245,0 | sim, forte |
    | Vacaria (A880, RS) | mar/2016 | 4 | 107,8 | sim, forte |
    | Santa Rosa (A810, RS) | dez/2018 | 3 | 107,2 | sim, fraco |
    | Palmeira das Missões (A856, RS) | mar/2010 | 4 | 86,4 | não |
    | Clevelândia (A876, PR) | jan/2015 | 4 | 99,4 | não |
    | Major Vieira (A864, SC) | out/2016 | 3 | 50,0 | não |

    Dos 5 620 valores, 3 394 caem dentro das janelas. Nos meses de junho a novembro (os que têm dados em 2026), a R8 só afeta Foz do Iguaçu em jul/2010 e out/2013 e Castro em nov/2015. Em 2026 não removeu nada.
- **Desvio em relação a Andrade et al. (R7 e R8):** Nos testes espaciais, Andrade et al. (2025, p. 7) usam o raio de 75 km, mas só filtram estações que tenham **pelo menos 3 vizinhas**. Este estudo aceita **1 vizinha**. Das 34 sequências removidas pela R7, 13 se apoiam numa vizinha só (7 das 14 da La Niña e 6 das 20 dos arquivos de 2013 a 2026), 18 em duas e só 3 em três ou mais. Na R8, 4 dos 8 meses se apoiam numa vizinha só em todos os dias de chuva generalizada (Foz do Iguaçu em jul/2010 e out/2013, Castro em nov/2015 e Vacaria em mar/2016), Santa Rosa em dez/2018 numa só em 2 dos 3 dias, e os outros 3 em duas; nenhum em três. Ou seja, com o mínimo de 3 vizinhas de Andrade et al., quase nenhuma dessas remoções poderia ser feita. **Decisão da equipe (07/12/2026): manter 1 vizinha.** A rede do INMET na região é esparsa; com o mínimo de 3, as regras quase não poderiam ser aplicadas, e os pluviômetros parados ficariam na base. Para reduzir o risco de uma vizinha com defeito, a R7 e a R8 exigem que **todas** as vizinhas confirmem a chuva.

### Total removido

| Variável | Valores horários válidos | Removidos | % |
|---|---|---|---|
| Chuva | 5 978 921 | 30 232 | 0,51 |
| Pressão | 6 251 368 | 630 | 0,01 |
| Tmáx | 6 230 496 | 196 | 0,003 |
| Tmín | 6 237 571 | 266 | 0,004 |
| Umidade | 6 110 950 | 1 153 | 0,02 |

Cerca de 0,5 % da chuva e no máximo 0,02 % de cada uma das outras variáveis foi removido. Sem os arquivos da La Niña, a chuva removida seria 0,33 %. Isso está de acordo com Andrade et al. (2025, p. 9, Tabela 10), que acharam a temperatura horária do INMET praticamente sem erros automáticos (0,00 %).

### Verificado e deliberadamente **não** removido

- **Grande variação de temperatura dentro da mesma hora** (Tmáx − Tmín > 8 °C; 1 745 horas nos dados brutos das janelas de 2013 a 2026 e 298 na da La Niña; nenhuma regra trata esse caso, mas 9 das 1 745 horas perderam Tmáx ou Tmín por outras regras, R3 ou R6): concentra-se em tardes de verão e coincide com quedas bruscas, típicas de frente de tempestade. Na La Niña, as horas se espalham por 70 estações (nenhuma com mais de 11 horas), e a maioria cai entre 17 e 20 UTC (202 das 298) e de novembro a janeiro (188).
- **Saltos de umidade de 40–50 pontos em uma hora**: acompanham as quedas de temperatura das tempestades.
- **Temperaturas extremas** (Tmáx ou temperatura do ar > 40 °C em 105 horas nos arquivos brutos de 2013 a 2026; 5 delas, todas de Cruz Alta, A853, perderam algum valor pela R3: em 12/11/2026, às 14, 15 e 16 UTC, a Tmáx, de 41,7, 42,5 e 42,7 °C; em 10/11/2026, às 17 e 18 UTC, só a Tmín, de 40,6 e 41,0 °C, e a Tmáx dessas duas horas ficou; umidade < 15 % em 1 112 horas). Nos arquivos de 2013 a 2019 (84 horas), a maior parte vem com ar seco (umidade mediana de 29 %), como se espera do calor real; as exceções com umidade alta (47 a 78 %) são de Colombo (seção 9) e de Rancho Queimado (A870, SC) em nov–dez/2019, fora da janela do evento fraco. Nos de 2026, as **21 horas** são de três estações (Cruz Alta, Lavras do Sul e Santa Rosa, RS) e **não** são calor real: ver seção 9. Na janela da La Niña, umidade < 15 % em 233 horas.
- **Chuva > 50 mm/h** (79 horas nos arquivos de 2013 a 2026, 46 delas dentro das janelas, e 7 na janela da La Niña): dentro do observado em tempestades no Sul. O máximo é 94,4 mm/h (88,2 dentro das janelas). O limite de plausibilidade da OMM usado na R1 (Zahumenský, 2004, p. 6) é de 0 a 40 mm **por minuto**, não por hora, e por isso não serve de comparação para esses valores horários.
- **Rio do Campo (A861, SC), abril de 2011**: o sensor de temperatura registrou valores impossíveis, como Tmín de 44,9 °C numa tarde e Tmáx de −9,6 °C às 9 h locais, intercalados com horas vazias. Nenhuma regra horária os pega, porque não são picos isolados nem passam dos limites físicos. **Mesmo assim, não chegam à base:** em todos esses dias a estação tem menos de 20 horas de temperatura, e a regra de completude (seção 4) deixa o dia ausente. Conferido dia a dia de 25/03 a 30/04/2011.
- **Estação JOIA (B835)**: a pressão fica, em mediana, 38 hPa abaixo do esperado pela altitude informada. Provável erro na altitude do cabeçalho, não na medição. Como a pressão vai ser comparada entre eventos **da mesma estação**, isso não afeta o estudo. A estação é nova (2026) e fica registrada para a etapa 4.
- **Bom Jardim da Serra – Morro da Igreja (A845), out–nov/2014**: temperatura do ar presa em 0,0 em 82 horas, entre 15/10 e 23/11/2014 (e em mais 21 horas de 4 a 6/12/2014, 103 no total), e Tmín alternando entre 0,0 e valores negativos (ex.: −4,7 °C). É defeito, mas está **fora** de todas as janelas dos eventos (a janela neutra termina em maio de 2014), então não entra na base.

## 4. Montagem dos dias

### Horário local

Os arquivos do INMET estão em **UTC**. Os dias são montados no **horário local do Sul (UTC−3)**, para que "um dia" seja de 00h a 24h no relógio local.

O INMET registra dois tipos de valor, e cada um entra no dia certo:

| Tipo | Variáveis | O valor carimbado às H UTC é… | Pertence ao dia local de |
|---|---|---|---|
| Instantâneo | pressão, umidade | a leitura **no instante** H | H − 3 h |
| Acumulado na hora anterior | chuva, Tmáx, Tmín | o total ou extremo **entre H−1 e H** | H − 1 h − 3 h |

Exemplo: a chuva carimbada às 03 UTC do dia 2 caiu entre 23h e 00h locais do **dia 1**, e entra no dia 1.

### Cálculo diário

| Variável | Cálculo | Mínimo de horas válidas no dia |
|---|---|---|
| Chuva (mm) | soma | **24 de 24** |
| Tmáx (°C) | maior valor | 20 de 24 |
| Tmín (°C) | menor valor | 20 de 24 |
| Umidade (%) | média | 20 de 24 |
| Pressão (hPa) | média | 20 de 24 |

Dia que não atinge o mínimo fica **ausente** para aquela variável.

- **Chuva exige o dia completo** porque é uma soma: uma hora faltando pode ser justamente a hora da chuva, e o total do dia ficaria subestimado sem que ninguém soubesse.
- **As outras exigem 20 horas** (até 4 faltando). Andrade et al. (2025, p. 5) aceitam sequências de falhas consecutivas de até 4 h no período noturno e até 2 h no diurno, preenchendo-as por interpolação. Aqui **nada é interpolado**: o dia só usa horas medidas, e com no máximo 4 faltando o máximo, o mínimo e a média do dia continuam representativos. O limite de 20 horas é uma escolha deste estudo e **não** equivale ao de Andrade et al.: aceita até 4 horas seguidas faltando a qualquer hora do dia, inclusive à tarde, quando a Tmáx costuma ocorrer, onde Andrade et al. aceitam só 2 h seguidas. Por outro lado, rejeita um dia com 5 ou mais horas faltando espalhadas, que Andrade et al. preencheriam.
- Impacto medido (Tmáx e Tmín, junho a novembro das janelas de 2013/14, 2015/16, 2018/19 e 2026/27, dias com pelo menos 1 hora de dado; base de 07/12/2026): exigir 24/24 descartaria 12,1 % desses dias; com 20/24 descarta 5,9 %.
- Os dias incompletos aceitos (20 a 23 horas) pesam mais em **2026/27**: são 16,1 % dos dias com Tmáx válida, contra 1,7 % a 3,1 % nos outros eventos (janela inteira). Como uma hora faltando pode ser a hora do máximo, esses dias podem subestimar um pouco a Tmáx (e superestimar a Tmín). Estimativa do efeito em 2026/27 (jun–nov): aplicando o padrão de horas faltantes de cada dia incompleto aos dias completos da mesma estação, a Tmáx do dia fica em média 0,03 °C abaixo, e a média da Tmáx de todos os dias válidos, cerca de 0,005 °C abaixo; na Tmín, o efeito é de 0,04 °C por dia e cerca de 0,006 °C na média.

O número de horas válidas de cada variável fica em colunas próprias da base (`n_precip`, `n_tmax`…), para que a regra possa ser endurecida depois sem rodar a limpeza de novo.

### Coerência diária

Depois de montar os dias, confere-se se Tmáx do dia ≥ Tmín do dia (regra **D1**). Nenhum dia violou a regra.

## 5. Janela de cada evento

A base guarda só os dias da janela de junho a maio de cada evento (etapa 1), em horário local:

| Classe | Evento | De | Até |
|---|---|---|---|
| la nina | 2010/11 | 01/06/2010 | 31/05/2011 |
| neutro | 2013/14 | 01/06/2013 | 31/05/2014 |
| forte | 2015/16 | 01/06/2015 | 31/05/2016 |
| fraco | 2018/19 | 01/06/2018 | 31/05/2019 |
| em estudo | 2026/27 | 01/06/2026 | 31/05/2027 (dados publicados até 30/11/2026) |

O último dia de 2026 (30/11) tem a chuva ausente por construção: as horas que fecham esse dia são de 01/12 UTC, ainda não publicadas. Nesse dia, Tmáx e Tmín usam no máximo 20 horas e umidade e pressão no máximo 21, o que ainda atende ao mínimo de 20 (seção 4).

## 6. Resultado

### Arquivos gerados em `dados_processados/limpeza/`

| Arquivo | Conteúdo |
|---|---|
| `base_diaria_limpa.csv` | Uma linha por **estação × dia**, na janela de cada evento |
| `valores_removidos.csv` | Cada valor removido: estação, data/hora, variável, valor original e regra |
| `chuva_sequencias_zero_avaliadas.csv` | As 413 sequências de chuva zero avaliadas pela R7, com a chuva das vizinhas e a decisão |
| `chuva_meses_avaliados.csv` | Os 665 estação-mês avaliados pela R8, com o número de dias de chuva generalizada e de dias secos, a chuva da estação e a soma da menor chuva entre as vizinhas, dia a dia, nesses dias e a decisão |
| `relatorio_limpeza.md` | Contagens geradas automaticamente pelo script |

### Colunas da base diária

| Coluna | Significado |
|---|---|
| `classe`, `evento` | la nina / neutro / fraco / forte / em estudo; 2010/11, 2013/14, 2015/16, 2018/19, 2026/27 |
| `codigo`, `estacao`, `uf`, `latitude`, `longitude`, `altitude` | identificação da estação (cabeçalho do arquivo do INMET) |
| `data` | dia local (AAAA-MM-DD) |
| `precip_mm`, `tmax_c`, `tmin_c`, `ur_pct`, `pressao_hpa` | as 5 variáveis diárias (vazio = ausente) |
| `n_precip`, `n_tmax`, `n_tmin`, `n_ur`, `n_pressao` | horas válidas usadas em cada variável |

### Dias-estação na base diária

| Evento | Estações | Dias-estação | Chuva | Tmáx | Tmín | Umidade | Pressão |
|---|---|---|---|---|---|---|---|
| 2010/11 | 78 | 27 812 | 24 152 | 25 711 | 25 711 | 25 579 | 25 720 |
| 2013/14 | 81 | 29 385 | 26 133 | 27 550 | 27 547 | 27 130 | 27 581 |
| 2015/16 | 86 | 30 134 | 24 084 | 26 567 | 26 564 | 25 961 | 26 639 |
| 2018/19 | 94 | 33 426 | 28 990 | 30 434 | 30 437 | 28 358 | 30 496 |
| 2026/27 | 147 | 26 901 | 14 726 | 18 574 | 18 687 | 17 801 | 18 899 |

"Estações" e "Dias-estação" contam todas as linhas da base diária, inclusive as que não têm nenhuma variável válida; as colunas das variáveis contam só os dias com valor válido. Estações com pelo menos um dia válido: 78, 81, 83, 92 e 140. As que só têm linhas vazias são A804 em 2015/16; A870 e B806 em 2015/16, cujos arquivos começam em 31/05/2016 e 01/06/2016 (2 e 1 linhas): B806 entra só pelas horas de 00 a 02 UTC de 01/06, que no horário local caem em 31/05; A870 entra com 30/05 (horas de 00 a 02 UTC de 31/05) e com 31/05 inteiro, que fica vazio porque as primeiras 87 horas do arquivo (até 03/06/2016, 14 UTC) estão com `-9999`; A825 e A847 em 2018/19; e 7 estações em 2026/27 (A816, A817, A824, A846, A857, A858 e B857).

Em 2026/27 a proporção é menor por causa das estações vazias e da falha de julho já descritas na etapa 2 (seções 5.2 e 5.3). A limpeza **não** decide o que fazer com elas; isso é seleção de estações, tema da etapa 4.

## 7. Como reproduzir

```
python scripts/limpeza.py
```

Requer Python 3 com `pandas` e `numpy`, nas versões fixadas em `requirements.txt` (raiz do repositório). O script lê `dados_brutos/` e reescreve tudo em `dados_processados/limpeza/`. Leva poucos minutos. Ao final, ele mostra na tela um resumo; na versão atual: `821 arquivos | 32477 valores horários removidos | 147658 linhas na base diária -> ...` (seguido da pasta de saída).

**Inclusão da La Niña (02/12/2026):** bastou acrescentar a pasta `la_nina` à lista `EVENTOS` do script, com a janela 01/06/2010 a 31/05/2011. Nenhuma regra mudou. Depois de rodar, a base diária dos quatro eventos que já existiam foi comparada com a versão anterior e ficou **idêntica**, linha a linha. Os valores removidos e as sequências da R7 desses eventos (304, naquela data) também eram os mesmos. Isso era esperado, porque as regras comparam cada estação só com ela mesma ou com vizinhas **no mesmo período**. Todos os limites das regras estão no topo do script, com os mesmos nomes usados aqui.

**Atualização de 2026 (05/12/2026):** os 147 arquivos de `dados_brutos/2026/` foram trocados pela versão publicada até 30/11/2026 (antes, até 31/10/2026). Nenhuma regra mudou. Além de acrescentar novembro, o INMET revisou trechos de julho a outubro de 2026 em 18 estações. Nas 5 variáveis do estudo (14 estações), a revisão apagou 8 282 valores horários, acrescentou 963 e não alterou nenhum; só de chuva, foram apagadas 5 442 horas, em Ivaí, Castro, Nova Fátima e Japira. Depois de rodar de novo, a base diária e os valores removidos da La Niña e dos três eventos de referência ficaram **idênticos** aos anteriores. Mudou só 2026: 413 sequências da R7 avaliadas (antes 419), 25 393 valores horários removidos (antes 27 614) e 147 658 linhas na base diária (antes 143 248). As mudanças por regra estão na seção 3.

**Revisão de 07/12/2026:** depois de uma revisão independente, a R7 passou a ser recalculada sem os trechos já removidos das vizinhas, e entrou a R8 (seção 3). As outras regras não mudaram, e os dados brutos são os mesmos. Os valores horários removidos passaram de 25 393 para 32 477, todos de chuva (R7: 23 148 → 24 612; R8: 5 620). A base diária continua com 147 658 linhas e mudou só na chuva (colunas `precip_mm` e `n_precip`), em 6 estação-evento: Foz do Iguaçu e Xanxerê em 2010/11, Foz do Iguaçu em 2013/14, Castro e Vacaria em 2015/16 e Santa Rosa em 2018/19. Os dias-estação com chuva válida passaram de 24 228 para 24 152 (2010/11), de 26 164 para 26 133 (2013/14), de 24 130 para 24 084 (2015/16) e de 29 020 para 28 990 (2018/19); 2026/27 não mudou (14 726).

## 8. Pontos levados para a próxima etapa (montagem da base)

1. **Selecionar as estações**: qual o mínimo de dias válidos por mês, e se a comparação usa só estações presentes em todos os eventos (etapa 2, seção 5.4).
2. Decidir sobre as **estações vazias** de 2026 e a **falha de julho de 2026**.
3. Agregar os dias em **meses** (ou outra escala) e calcular **anomalias**, para comparar eventos sem misturar clima local com sinal do ENOS.
4. Juntar o **RONI/ONI** como rótulo (nunca como variável da redução de dimensionalidade).
5. Conferir a altitude da estação **JOIA (B835)** se a pressão absoluta for usada.

**Situação depois da etapa 4** (`docs/04_montagem_base/MONTAGEM_BASE.md`): os itens 1 a 4 foram resolvidos na montagem da base. O item 5 deixou de ser necessário: a análise usa a **anomalia** da pressão de cada estação, e não a pressão absoluta, e a JOIA, estação nova de 2026 sem histórico, não entra na base. A etapa 4 também acrescentou uma **conferência espacial da pressão** entre estações vizinhas, que encontrou sensores desregulados e estações que mudaram de lugar (seção 4 daquele documento). Dos 47 estação-mês marcados (`dados_processados/montagem_base/pressao_marcados.csv`, versão de 05/12/2026), 30 são de 2026, 11 da La Niña (todos de Santana do Livramento, que mudou de lugar) e 6 dos eventos de referência.

## 9. Limitações

- As regras são **automáticas**. Andrade et al. (2025, p. 10) recomendam uma inspeção visual final das séries, que ainda pode encontrar erros sutis.
- A R7 depende de vizinhas: uma estação isolada com pluviômetro parado não é detectada (**139** das 413 sequências, 109 nos arquivos de 2013 a 2026 e 30 nos da La Niña, não tinham nenhuma vizinha com dados suficientes para comparar e foram mantidas).
- **A R7 e a R8 aceitam 1 vizinha só**, enquanto Andrade et al. (2025, p. 7) exigem pelo menos 3. Das 34 sequências removidas pela R7, 13 se apoiam numa vizinha só; dos 8 meses removidos pela R8, 4 (seção 3, "Desvio em relação a Andrade et al."). Se essa vizinha tiver um defeito que as regras não pegam, a decisão pode estar errada. A equipe decidiu manter 1 vizinha (seção 3).
- **A R8 remove o mês inteiro**, então pode levar junto horas em que o pluviômetro funcionou. Exemplos: Major Vieira (A864, SC) registrou 109,8 mm em out/2016 (fora das janelas), mas < 1 mm nos 3 dias de chuva generalizada; Vacaria (A880, RS) registrou 46,6 mm em mar/2016 (janela forte), em 465 horas com dado, 45 delas de exatamente 0,2 mm. E a R8 só pega o pluviômetro que fica **seco** (< 1 mm) nos dias de chuva generalizada: um que registra só parte da chuva, ou um mês com menos de 3 desses dias, passa.
- **Erro contínuo de temperatura não é detectado.** As regras pegam picos, zeros, repetições e travamentos, mas não um sensor que mede errado de forma contínua. Exemplo: Colombo (B806, PR) tem Tmáx diária de até 44,7 °C em fevereiro de 2019, e a média do mês ficou 6,6 °C acima da de Curitiba, a vizinha. Esses valores continuam na base diária. **Não afetam a análise:** Colombo não tem dados nos três eventos de referência (só em 2018/19), então não tem normal e por isso não entra na base final (etapa 4). A verificação espacial da etapa 4 para as outras variáveis (limitação 4 daquele documento) também não achou nenhum defeito comprovado entre as estações que entram na base.
- **Leituras erráticas que duram mais de 3 horas também passam**, porque a R3 só pega picos de até 3 h. Exemplo, nos dados de novembro de 2026: Cruz Alta (A853, RS) tem horas em que a temperatura salta de cerca de 25 °C para mais de 40 °C e volta (ex.: 10/11, das 13h às 16h locais), e 16 horas de pressão acima de 1 000 hPa (8 continuam depois da limpeza), numa estação cuja pressão horária de novembro tem mediana de 965 hPa. Na base diária, a Tmáx dela chega a 41,0, 44,5, 44,2 e 42,4 °C em 6, 10, 15 e 16/11, enquanto Cruz Alta – Centro (B833), a 6 km, marcou 31,8, 28,0, 32,9 e 34,0 °C. Lavras do Sul (B853) e Santa Rosa (A810) também têm horas com temperatura do ar acima de 40 °C incompatíveis com calor real (ex.: Santa Rosa, 42,4 °C à meia-noite local com umidade de 100 %), mas sem Tmáx válida nessas horas. **Não afetam a análise:** nenhuma das três estações entra na base final de 2026 (etapa 4).
- Não foram aplicados os testes **espaciais** de Andrade et al. (2025, p. 6–8), de regressão e de corroboração de anomalias entre vizinhas. A corroboração compara cada dia com a média de longo prazo da estação para aquela época do ano (janela de 31 dias), e este estudo tem só um ano por evento, sem série longa para essa média. A regressão entre vizinhas também não foi aplicada: para a pressão, a etapa 4 usa uma conferência mais simples, entre pares de vizinhas; para as outras variáveis, as diferenças entre vizinhas são conferidas na etapa 4 (limitação 4). Para a **pressão**, que é a variável mais sensível a sensores desregulados, a etapa 4 faz uma conferência própria entre vizinhas (`docs/04_montagem_base/MONTAGEM_BASE.md`, seção 4).
- A temperatura do ar (bulbo seco) foi lida só como apoio da R5; ela não está entre as variáveis do estudo.

## 10. Referências

Cópias dos documentos, origem exata e trechos usados: `docs/referencias/` (uma pasta por referência, com um `FONTE.md`).

- ANDRADE, B. C. de; MIRANDA, P.; SIQUEIRA, V.; FAN, F.; PAIVA, R.; RUHOFF, A.; WARREN, M. Metodologia de controle e garantia de qualidade de dados meteorológicos medidos observados com foco no cálculo da evapotranspiração de referência. In: SIMPÓSIO BRASILEIRO DE RECURSOS HÍDRICOS, 26., 2025, Vitória. *Anais* [...]. [S.l.]: ABRHidro, 2025. ISSN 2318-0358. Disponível em: <https://files.abrhidro.org.br/Eventos/Trabalhos/248/XXVI-SBRH0441-1-20250623-153126.pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/Andrade_et_al_2025_Controle_Qualidade_INMET/`.
- DURRE, I.; MENNE, M. J.; GLEASON, B. E.; HOUSTON, T. G.; VOSE, R. S. Comprehensive automated quality assurance of daily surface observations. *Journal of Applied Meteorology and Climatology*, v. 49, n. 8, p. 1615–1633, 2010. (Citado por Andrade et al., 2025; não consultado diretamente.)
- ZAHUMENSKÝ, I. *Guidelines on Quality Control Procedures for Data from Automatic Weather Stations*. Geneva: World Meteorological Organization, 2004. (CBS/OPAG-IOS/ET AWS-3/Doc. 4(1)). Disponível em: <https://old.wmo.int/extranet/pages/prog/www/OSY/Meetings/ET-AWS3/Doc4(1).pdf>. Acesso em: 02 dez. 2026. Pasta: `docs/referencias/Zahumensky_2004_WMO_QC_Estacoes_Automaticas/`.
- INSTITUTO NACIONAL DE METEOROLOGIA (INMET). *Dados históricos anuais das estações automáticas*. <https://portal.inmet.gov.br/dadoshistoricos>. Data de referência do download: 17 nov. 2026 (2013 a 2016, 2018 e 2019), 05 dez. 2026 (2026, até 30/11/2026) e 02 dez. 2026 (2010 e 2011).
