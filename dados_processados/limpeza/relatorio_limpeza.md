# Relatório da limpeza (etapa 3)

> Gerado automaticamente por `scripts/limpeza.py`. Não editar à mão. Explicação em `docs/03_limpeza/LIMPEZA.md`.

- Arquivos lidos: **821**
- Valores horários removidos: **32477** · valores diários removidos (coerência diária): **0**

## Valores horários removidos por variável

| variável | valores horários válidos (antes) | removidos | % removido |
|---|---|---|---|
| precip | 5978921 | 30232 | 0.506 |
| pressao | 6251368 | 630 | 0.01 |
| tmax | 6230496 | 196 | 0.003 |
| tmin | 6237571 | 266 | 0.004 |
| ur | 6110950 | 1153 | 0.019 |

## Valores horários removidos por regra

| regra | precip | pressao | tmax | tmin | ur |
|---|---|---|---|---|---|
| R1 faixa física | 0 | 0 | 0 | 0 | 0 |
| R2 Tmín > Tmáx na mesma hora | 0 | 0 | 1 | 1 | 0 |
| R3 pico isolado | 0 | 138 | 12 | 16 | 0 |
| R4 zero falso | 0 | 0 | 0 | 5 | 0 |
| R5 congelamento simultâneo | 0 | 360 | 158 | 158 | 360 |
| R6 valor repetido | 0 | 132 | 25 | 86 | 793 |
| R7 pluviômetro parado | 24612 | 0 | 0 | 0 | 0 |
| R8 chuva das vizinhas não registrada | 5620 | 0 | 0 | 0 | 0 |

## Valores horários removidos por regra e pasta

| regra | la_nina | neutro | forte | fraco | 2026 |
|---|---|---|---|---|---|
| R2 Tmín > Tmáx na mesma hora | 0 | 0 | 0 | 0 | 2 |
| R3 pico isolado | 2 | 3 | 0 | 3 | 158 |
| R4 zero falso | 0 | 4 | 0 | 0 | 1 |
| R5 congelamento simultâneo | 0 | 0 | 0 | 0 | 1036 |
| R6 valor repetido | 252 | 282 | 163 | 114 | 225 |
| R7 pluviômetro parado | 13048 | 4964 | 3925 | 2217 | 458 |
| R8 chuva das vizinhas não registrada | 1488 | 744 | 2648 | 740 | 0 |

## Sequências longas de chuva zero (R7)

- Avaliadas (≥ 15 dias seguidos com 0,0 mm): **413**
- Removidas (todas as vizinhas a até 75 km com ≥ 50 mm no período): **34**
- Mantidas: **379** (seca real ou sem vizinhas para comparar)

Lista completa: `chuva_sequencias_zero_avaliadas.csv`.

## Meses sem a chuva das vizinhas (R8)

- Avaliados (≥ 3 dias com ≥ 10 mm em todas as vizinhas a até 75 km e a estação com < 1 mm em pelo menos um deles): **665**
- Removidos (estação com < 1 mm em todos esses dias, com a menor chuva das vizinhas, dia a dia, somando ≥ 50 mm): **8**

| codigo | mes | dias_chuva_generalizada | dias_secos_na_estacao | chuva_estacao_nesses_dias_mm | menor_chuva_vizinhas_nesses_dias_mm | decisao |
|---|---|---|---|---|---|---|
| A810 | 2018-12 | 3 | 3 | 0.2 | 107.2 | removida (chuva das vizinhas não registrada) |
| A819 | 2015-11 | 12 | 12 | 0.2 | 245.0 | removida (chuva das vizinhas não registrada) |
| A846 | 2010-07 | 4 | 4 | 0.2 | 75.6 | removida (chuva das vizinhas não registrada) |
| A846 | 2013-10 | 5 | 5 | 2.0 | 138.8 | removida (chuva das vizinhas não registrada) |
| A856 | 2010-03 | 4 | 4 | 0.0 | 86.4 | removida (chuva das vizinhas não registrada) |
| A864 | 2016-10 | 3 | 3 | 0.2 | 50.0 | removida (chuva das vizinhas não registrada) |
| A876 | 2015-01 | 4 | 4 | 0.0 | 99.4 | removida (chuva das vizinhas não registrada) |
| A880 | 2016-03 | 4 | 4 | 2.2 | 107.8 | removida (chuva das vizinhas não registrada) |

Lista completa: `chuva_meses_avaliados.csv`.

## Coerência diária

Dias com Tmáx < Tmín (os dois valores removidos): **0**

## Base diária final (janela de cada evento)

Dias-estação com valor válido em cada variável:

| evento | estacoes | dias_estacao | precip | tmax | tmin | ur | pressao |
|---|---|---|---|---|---|---|---|
| 2010/11 | 78 | 27812 | 24152 | 25711 | 25711 | 25579 | 25720 |
| 2013/14 | 81 | 29385 | 26133 | 27550 | 27547 | 27130 | 27581 |
| 2015/16 | 86 | 30134 | 24084 | 26567 | 26564 | 25961 | 26639 |
| 2018/19 | 94 | 33426 | 28990 | 30434 | 30437 | 28358 | 30496 |
| 2026/27 | 147 | 26901 | 14726 | 18574 | 18687 | 17801 | 18899 |
