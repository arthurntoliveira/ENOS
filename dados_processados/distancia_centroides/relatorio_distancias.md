# Relatório da etapa 6: distância entre centroides

Gerado por `scripts/distancia_centroides.py`. Explicação completa em `docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md`.

Parâmetros: 9999 permutações (Monte Carlo), 9999 reamostras de bootstrap, semente 42, intervalos de 95 %.

Distâncias nas 5 anomalias padronizadas (média 0 e desvio padrão 1 em cada versão). O p-valor ajustado (Holm) considera as 3 respostas possíveis (neutro, fraco e forte); a La Niña é contraste e fica sem ajuste.

## Versão completa

819 linhas, 56 estações, meses [6, 7, 8, 9, 10, 11]. Reamostras de bootstrap descartadas (sem linha de alguma temporada): 0.

### Distância de 2026/27 a cada temporada

| Temporada | Linhas | Distância | IC 95 % (bootstrap) | Mais próxima entre as respostas (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | 198 | 1,422 | 1,184 a 1,805 | 0,0 |
| fraco (2018/19) | 198 | 0,752 | 0,542 a 1,184 | 92,9 |
| forte (2015/16) | 198 | 1,209 | 0,889 a 1,606 | 7,1 |
| La Niña (2010/11) | 153 | 1,911 | 1,629 a 2,304 | — |

### Testes de permutação

| Temporada | Esquema | Permutações | Menor p possível | p | p ajustado (Holm) |
|---|---|---|---|---|---|
| neutro (2013/14) | dentro do mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | 0,0003 |
| fraco (2018/19) | dentro do mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | 0,0003 |
| forte (2015/16) | dentro do mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | 0,0003 |
| La Niña (2010/11) | dentro do mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | — |

### 2026/27 está mais perto de A do que de B?

Diferença negativa: 2026/27 mais perto de A.

| A | B | Distância A − B | IC 95 % (bootstrap) | A mais perto (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | fraco (2018/19) | 0,670 | 0,431 a 0,855 | 0,0 |
| neutro (2013/14) | forte (2015/16) | 0,214 | −0,307 a 0,750 | 21,5 |
| neutro (2013/14) | La Niña (2010/11) | −0,488 | −0,701 a −0,279 | 100,0 |
| fraco (2018/19) | forte (2015/16) | −0,456 | −0,944 a 0,142 | 92,9 |
| fraco (2018/19) | La Niña (2010/11) | −1,158 | −1,368 a −0,883 | 100,0 |
| forte (2015/16) | La Niña (2010/11) | −0,702 | −1,260 a −0,126 | 99,2 |

### Diferença entre os centroides (2026/27 − temporada), por variável

Em unidades originais da anomalia; entre parênteses, a parcela da distância ao quadrado.

| Temporada | anom_chuva_mm_dia | anom_tmax_c | anom_tmin_c | anom_ur_pct | anom_pressao_hpa |
|---|---|---|---|---|---|
| neutro (2013/14) | 0,70 (3 %) | −0,14 (1 %) | 0,84 (21 %) | 4,84 (73 %) | −0,22 (3 %) |
| fraco (2018/19) | 0,76 (13 %) | −0,23 (6 %) | 0,09 (1 %) | 2,67 (79 %) | −0,09 (2 %) |
| forte (2015/16) | −0,61 (3 %) | −0,79 (26 %) | −0,77 (25 %) | 1,75 (13 %) | 0,65 (33 %) |
| La Niña (2010/11) | 2,06 (14 %) | −0,03 (0 %) | 1,05 (18 %) | 6,25 (67 %) | 0,01 (0 %) |

Desvios padrão usados na padronização (populacionais): anom_chuva_mm_dia 2,83; anom_tmax_c 1,28; anom_tmin_c 1,29; anom_ur_pct 3,98; anom_pressao_hpa 0,94.

## Versão mesmas estações

280 linhas, 24 estações, meses [6, 7, 8, 9, 10, 11]. Reamostras de bootstrap descartadas (sem linha de alguma temporada): 0.

### Distância de 2026/27 a cada temporada

| Temporada | Linhas | Distância | IC 95 % (bootstrap) | Mais próxima entre as respostas (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | 56 | 1,326 | 1,113 a 1,739 | 0,0 |
| fraco (2018/19) | 56 | 0,640 | 0,459 a 1,136 | 92,4 |
| forte (2015/16) | 56 | 1,127 | 0,772 a 1,546 | 7,6 |
| La Niña (2010/11) | 56 | 2,045 | 1,711 a 2,561 | — |

### Testes de permutação

| Temporada | Esquema | Permutações | Menor p possível | p | p ajustado (Holm) |
|---|---|---|---|---|---|
| neutro (2013/14) | mês inteiro (exato) | 64 | 0,0312 | 0,1562 | 0,4688 |
| neutro (2013/14) | estação-mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | 0,0003 |
| fraco (2018/19) | mês inteiro (exato) | 64 | 0,0312 | 0,7188 | 1,0000 |
| fraco (2018/19) | estação-mês (Monte Carlo) | 9999 | 0,0001 | 0,0832 | 0,0832 |
| forte (2015/16) | mês inteiro (exato) | 64 | 0,0312 | 0,5312 | 1,0000 |
| forte (2015/16) | estação-mês (Monte Carlo) | 9999 | 0,0001 | 0,0008 | 0,0016 |
| La Niña (2010/11) | mês inteiro (exato) | 64 | 0,0312 | 0,0938 | — |
| La Niña (2010/11) | estação-mês (Monte Carlo) | 9999 | 0,0001 | 0,0001 | — |

### 2026/27 está mais perto de A do que de B?

Diferença negativa: 2026/27 mais perto de A.

| A | B | Distância A − B | IC 95 % (bootstrap) | A mais perto (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | fraco (2018/19) | 0,686 | 0,349 a 0,880 | 0,0 |
| neutro (2013/14) | forte (2015/16) | 0,199 | −0,225 a 0,752 | 22,5 |
| neutro (2013/14) | La Niña (2010/11) | −0,719 | −1,025 a −0,423 | 100,0 |
| fraco (2018/19) | forte (2015/16) | −0,488 | −0,922 a 0,181 | 92,4 |
| fraco (2018/19) | La Niña (2010/11) | −1,405 | −1,609 a −1,033 | 100,0 |
| forte (2015/16) | La Niña (2010/11) | −0,917 | −1,591 a −0,309 | 99,9 |

### Diferença entre os centroides (2026/27 − temporada), por variável

Em unidades originais da anomalia; entre parênteses, a parcela da distância ao quadrado.

| Temporada | anom_chuva_mm_dia | anom_tmax_c | anom_tmin_c | anom_ur_pct | anom_pressao_hpa |
|---|---|---|---|---|---|
| neutro (2013/14) | −0,33 (1 %) | −0,21 (1 %) | 0,70 (15 %) | 4,91 (83 %) | 0,01 (0 %) |
| fraco (2018/19) | 0,22 (1 %) | −0,24 (8 %) | 0,04 (0 %) | 2,48 (90 %) | −0,04 (0 %) |
| forte (2015/16) | 0,08 (0 %) | −0,45 (9 %) | −0,55 (13 %) | 2,10 (21 %) | 0,90 (57 %) |
| La Niña (2010/11) | 1,99 (12 %) | −0,02 (0 %) | 1,24 (20 %) | 6,77 (66 %) | 0,34 (2 %) |

Desvios padrão usados na padronização (populacionais): anom_chuva_mm_dia 2,87; anom_tmax_c 1,34; anom_tmin_c 1,35; anom_ur_pct 4,08; anom_pressao_hpa 1,06.
