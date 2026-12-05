# Relatório da montagem da base (etapa 4)

> Gerado automaticamente por `scripts/montagem_base.py`. Não editar à mão. Explicação em `docs/04_montagem_base/MONTAGEM_BASE.md`.

- Regra do mês válido: no máximo 5 dias sem medição no total e 3 seguidos, em cada variável.
- Normal: média dos eventos 2013/14, 2015/16, 2018/19, exigindo o mês válido nos 3.
- Linhas na base final: **1689** · estações distintas: **70**

## Meses válidos por variável (todas as estações e eventos)

| variável | meses válidos (todos os eventos) | meses inválidos |
|---|---|---|
| chuva_mm_dia | 3540 | 1410 |
| tmax_c | 3931 | 1019 |
| tmin_c | 3936 | 1014 |
| ur_pct | 3755 | 1195 |
| pressao_hpa | 3941 | 1009 |

## Estação-mês com as 5 variáveis válidas

| evento | jun | jul | ago | set | out | nov | dez | jan | fev | mar | abr | mai | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2010/11 | 58 | 55 | 52 | 59 | 64 | 64 | 67 | 67 | 66 | 64 | 62 | 68 | 746 |
| 2013/14 | 61 | 62 | 65 | 69 | 75 | 73 | 69 | 69 | 68 | 69 | 64 | 57 | 801 |
| 2015/16 | 53 | 48 | 55 | 52 | 56 | 61 | 61 | 63 | 59 | 62 | 61 | 53 | 684 |
| 2018/19 | 60 | 65 | 63 | 65 | 66 | 68 | 72 | 68 | 69 | 68 | 64 | 65 | 793 |
| 2026/27 | 26 | 28 | 48 | 65 | 64 | 82 | 0 | 0 | 0 | 0 | 0 | 0 | 313 |

## Base final (mês válido e com normal)

| evento | jun | jul | ago | set | out | nov | dez | jan | fev | mar | abr | mai | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2010/11 | 18 | 18 | 24 | 29 | 31 | 33 | 33 | 37 | 35 | 36 | 24 | 24 | 342 |
| 2013/14 | 23 | 27 | 33 | 35 | 39 | 41 | 42 | 42 | 41 | 43 | 31 | 28 | 425 |
| 2015/16 | 23 | 27 | 33 | 35 | 39 | 41 | 42 | 42 | 41 | 43 | 31 | 28 | 425 |
| 2018/19 | 23 | 27 | 33 | 35 | 39 | 41 | 42 | 42 | 41 | 43 | 31 | 28 | 425 |
| 2026/27 | 7 | 5 | 10 | 11 | 16 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 72 |

| evento | estacoes |
|---|---|
| 2010/11 | 62 |
| 2013/14 | 70 |
| 2015/16 | 70 |
| 2018/19 | 70 |
| 2026/27 | 29 |

## Meses de 2026/27: por que entraram ou não

| situação | estação-mês |
|---|---|
| entraram na base | 72 |
| mês inválido em 2026/27 (regra 3/5) | 122 |
| mês válido, mas a estação não tem normal para o mês | 241 |
| inválido e sem normal | 447 |

## Meses de 2010/11 (La Niña): por que entraram ou não

| situação | estação-mês |
|---|---|
| entraram na base | 342 |
| mês inválido em 2010/11 (regra 3/5) | 61 |
| mês válido, mas a estação não tem normal para o mês | 404 |
| inválido e sem normal | 129 |

## Conferência: média das anomalias por evento (meses em que 2026/27 tem dados)

Só para conferir a montagem; não é resultado da análise. Nos 3 eventos de referência, a soma das médias tende a zero por construção.

| evento | anom_chuva_mm_dia | anom_tmax_c | anom_tmin_c | anom_ur_pct | anom_pressao_hpa |
|---|---|---|---|---|---|
| 2010/11 | -1.78 | -0.36 | -1.0 | -3.16 | 0.11 |
| 2013/14 | -0.42 | -0.25 | -0.79 | -1.75 | 0.34 |
| 2015/16 | 0.89 | 0.4 | 0.82 | 1.33 | -0.54 |
| 2018/19 | -0.48 | -0.15 | -0.04 | 0.42 | 0.21 |
| 2026/27 | 0.28 | -0.38 | 0.05 | 3.09 | 0.11 |

## Conferência da pressão entre vizinhas

- Pares estação × vizinha (até 150 km) avaliados mês a mês: **28708**
- Limite: mediana dos desvios > 2.5 hPa, com pelo menos 2 vizinhas; teste repetido até nenhuma estação passar do limite.
- Estação-mês marcados: **47** (30 com mudança de lugar no cabeçalho)

Desvio absoluto dos pares (hPa), antes de remover os marcados:

| grupo | mediana | p90 | p99 | p99,9 |
|---|---|---|---|---|
| 2010/11 | 0.2 | 0.75 | 15.15 | 15.93 |
| 2026/27 | 0.7 | 3.5 | 24.1 | 24.5 |
| referência | 0.1 | 0.45 | 1.5 | 16.4 |

Estação-mês marcados (lista completa em `pressao_marcados.csv`; todos os pares em `pressao_pares.csv`):

| codigo | estacao | evento | removido | meses | desvio_mediano_hpa | pares |
|---|---|---|---|---|---|---|
| A804 | SANTANA DO LIVRAMENTO | 2010/11 | todas as variáveis do mês | 6, 7, 8, 9, 11, 12, 1, 2, 3, 4, 5 | -15.1 | 5 |
| A804 | SANTANA DO LIVRAMENTO | 2013/14 | todas as variáveis do mês | 6, 11, 12 | -14.62 | 5 |
| A804 | SANTANA DO LIVRAMENTO | 2018/19 | todas as variáveis do mês | 10, 11 | 5.885 | 6 |
| A898 | CAMPOS NOVOS | 2018/19 | só a pressão do mês | 2 | -16.6 | 11 |
| A802 | RIO GRANDE | 2026/27 | só a pressão do mês | 6, 7, 8, 10 | -3.365 | 3 |
| A804 | SANTANA DO LIVRAMENTO | 2026/27 | todas as variáveis do mês | 6, 10, 11 | 7.78 | 5 |
| A810 | SANTA ROSA | 2026/27 | todas as variáveis do mês | 9, 10, 11 | -5.75 | 5 |
| A811 | CANGUCU | 2026/27 | só a pressão do mês | 6, 7 | -2.875 | 5 |
| A819 | CASTRO | 2026/27 | todas as variáveis do mês | 8, 9, 10, 11 | -3.1500000000000004 | 7 |
| A837 | SOLEDADE | 2026/27 | só a pressão do mês | 8, 9, 10, 11 | 2.65 | 12 |
| A898 | CAMPOS NOVOS | 2026/27 | só a pressão do mês | 6, 7, 8, 9, 10, 11 | -23.7 | 12 |
| B804 | LARANJEIRAS DO SUL | 2026/27 | todas as variáveis do mês | 8, 9, 10, 11 | -7.3 | 6 |
