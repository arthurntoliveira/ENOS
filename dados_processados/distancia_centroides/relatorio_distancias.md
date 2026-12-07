# Relatório da etapa 6: distância entre centroides

Gerado por `scripts/distancia_centroides.py`. Explicação completa em `docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md`.

Parâmetros: 999999 permutações (Monte Carlo), 9999 reamostras de bootstrap, semente 42, intervalos de 95 %.

Distâncias nas 5 anomalias padronizadas (média 0 e desvio padrão 1 em cada versão). O p-valor ajustado (Holm) considera as 3 respostas possíveis (neutro, fraco e forte); a La Niña é contraste e fica sem ajuste.

## Versão completa

809 linhas, 56 estações, meses [6, 7, 8, 9, 10, 11]. Reamostras de bootstrap descartadas (sem linha de alguma temporada): 0.

### Distância de 2026/27 a cada temporada

| Temporada | Linhas | Distância | IC 95 % (bootstrap) | Mais próxima entre as respostas (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | 196 | 1,424 | 1,185 a 1,806 | 0,0 |
| fraco (2018/19) | 196 | 0,764 | 0,548 a 1,200 | 92,5 |
| forte (2015/16) | 196 | 1,212 | 0,891 a 1,610 | 7,5 |
| La Niña (2010/11) | 149 | 1,884 | 1,603 a 2,269 | — |

### Testes de permutação

| Temporada | Esquema | Permutações | Menor p possível | p | p ajustado (Holm) |
|---|---|---|---|---|---|
| neutro (2013/14) | dentro do mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | < 0,0001 |
| fraco (2018/19) | dentro do mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | < 0,0001 |
| forte (2015/16) | dentro do mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | < 0,0001 |
| La Niña (2010/11) | dentro do mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | — |

### 2026/27 está mais perto de A do que de B?

Diferença negativa: 2026/27 mais perto de A.

| A | B | Distância A − B | IC 95 % (bootstrap) | A mais perto (% das reamostras) |
|---|---|---|---|---|
| neutro (2013/14) | fraco (2018/19) | 0,660 | 0,425 a 0,846 | 0,0 |
| neutro (2013/14) | forte (2015/16) | 0,212 | −0,309 a 0,749 | 21,6 |
| neutro (2013/14) | La Niña (2010/11) | −0,459 | −0,656 a −0,266 | 100,0 |
| fraco (2018/19) | forte (2015/16) | −0,448 | −0,945 a 0,160 | 92,5 |
| fraco (2018/19) | La Niña (2010/11) | −1,119 | −1,312 a −0,852 | 100,0 |
| forte (2015/16) | La Niña (2010/11) | −0,672 | −1,235 a −0,100 | 99,0 |

### Diferença entre os centroides (2026/27 − temporada), por variável

Em unidades originais da anomalia; entre parênteses, a parcela da distância ao quadrado.

| Temporada | anom_chuva_mm_dia | anom_tmax_c | anom_tmin_c | anom_ur_pct | anom_pressao_hpa |
|---|---|---|---|---|---|
| neutro (2013/14) | 0,67 (3 %) | −0,13 (1 %) | 0,83 (21 %) | 4,83 (73 %) | −0,22 (3 %) |
| fraco (2018/19) | 0,81 (14 %) | −0,23 (6 %) | 0,09 (1 %) | 2,67 (78 %) | −0,10 (2 %) |
| forte (2015/16) | −0,64 (4 %) | −0,79 (26 %) | −0,77 (24 %) | 1,77 (14 %) | 0,65 (33 %) |
| La Niña (2010/11) | 2,03 (15 %) | −0,05 (0 %) | 1,02 (18 %) | 6,13 (67 %) | −0,01 (0 %) |

Desvios padrão usados na padronização (populacionais): anom_chuva_mm_dia 2,80; anom_tmax_c 1,28; anom_tmin_c 1,29; anom_ur_pct 3,96; anom_pressao_hpa 0,94.

### Sensibilidade

Distância de 2026/27 a cada temporada retirando linhas ou a umidade (padronização da versão inteira) e resposta possível mais próxima.

| Cenário | neutro (2013/14) | fraco (2018/19) | forte (2015/16) | La Niña (2010/11) | Mais próxima |
|---|---|---|---|---|---|
| todas as linhas | 1,424 | 0,764 | 1,212 | 1,884 | fraco (2018/19) |
| sem o mês 6 | 1,762 | 0,779 | 1,134 | 2,011 | fraco (2018/19) |
| sem o mês 7 | 1,348 | 0,679 | 1,462 | 2,009 | fraco (2018/19) |
| sem o mês 8 | 1,259 | 1,014 | 1,083 | 1,789 | fraco (2018/19) |
| sem o mês 9 | 1,548 | 1,094 | 0,909 | 2,256 | forte (2015/16) |
| sem o mês 10 | 1,384 | 0,857 | 0,995 | 1,703 | fraco (2018/19) |
| sem o mês 11 | 1,661 | 0,965 | 2,173 | 1,895 | fraco (2018/19) |
| sem a umidade | 0,737 | 0,362 | 1,127 | 1,075 | fraco (2018/19) |
| sem a estação A805 | 1,387 | 0,727 | 1,185 | 1,855 | fraco (2018/19) |

Bootstrap por mês (exato, 46656 sequências de meses, 0 descartadas): neutro (2013/14) 0,986 a 2,644; fraco (2018/19) 0,617 a 2,302; forte (2015/16) 0,608 a 2,872; La Niña (2010/11) 1,302 a 2,962. Mais próxima entre as respostas: neutro (2013/14) 6,6 %; fraco (2018/19) 67,6 %; forte (2015/16) 25,8 %.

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
| neutro (2013/14) | mês inteiro (exato) | 64 | 0,03125 | 0,1562 | 0,4688 |
| neutro (2013/14) | estação-mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | < 0,0001 |
| fraco (2018/19) | mês inteiro (exato) | 64 | 0,03125 | 0,7188 | 1,0000 |
| fraco (2018/19) | estação-mês (Monte Carlo) | 999999 | 0,000001 | 0,0805 | 0,0805 |
| forte (2015/16) | mês inteiro (exato) | 64 | 0,03125 | 0,5312 | 1,0000 |
| forte (2015/16) | estação-mês (Monte Carlo) | 999999 | 0,000001 | 0,0020 | 0,0040 |
| La Niña (2010/11) | mês inteiro (exato) | 64 | 0,03125 | 0,0938 | — |
| La Niña (2010/11) | estação-mês (Monte Carlo) | 999999 | 0,000001 | < 0,0001 | — |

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

### Sensibilidade

Distância de 2026/27 a cada temporada retirando linhas ou a umidade (padronização da versão inteira) e resposta possível mais próxima.

| Cenário | neutro (2013/14) | fraco (2018/19) | forte (2015/16) | La Niña (2010/11) | Mais próxima |
|---|---|---|---|---|---|
| todas as linhas | 1,326 | 0,640 | 1,127 | 2,045 | fraco (2018/19) |
| sem o mês 6 | 1,483 | 0,710 | 1,022 | 2,210 | fraco (2018/19) |
| sem o mês 7 | 1,303 | 0,691 | 1,233 | 2,074 | fraco (2018/19) |
| sem o mês 8 | 1,266 | 0,974 | 1,046 | 2,038 | fraco (2018/19) |
| sem o mês 9 | 1,449 | 1,006 | 0,803 | 2,463 | forte (2015/16) |
| sem o mês 10 | 1,240 | 0,639 | 1,100 | 1,879 | fraco (2018/19) |
| sem o mês 11 | 1,658 | 0,609 | 2,362 | 1,896 | fraco (2018/19) |
| sem a umidade | 0,554 | 0,201 | 1,003 | 1,194 | fraco (2018/19) |
| sem a estação A805 | 1,268 | 0,599 | 1,100 | 1,999 | fraco (2018/19) |

Bootstrap por mês (exato, 46656 sequências de meses, 0 descartadas): neutro (2013/14) 0,977 a 2,618; fraco (2018/19) 0,441 a 2,345; forte (2015/16) 0,692 a 3,102; La Niña (2010/11) 1,364 a 3,031. Mais próxima entre as respostas: neutro (2013/14) 5,7 %; fraco (2018/19) 72,7 %; forte (2015/16) 21,6 %.
