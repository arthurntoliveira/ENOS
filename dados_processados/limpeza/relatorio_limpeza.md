# Relatório da limpeza (etapa 3)

> Gerado automaticamente por `scripts/limpeza.py`. Não editar à mão. Explicação em `docs/03_limpeza/LIMPEZA.md`.

- Arquivos lidos: **821**
- Valores horários removidos: **27614** · valores diários removidos (coerência diária): **0**

## Valores horários removidos por variável

| variável | valores horários válidos (antes) | removidos | % removido |
|---|---|---|---|
| precip | 5903342 | 25481 | 0.432 |
| pressao | 6167921 | 574 | 0.009 |
| tmax | 6148929 | 190 | 0.003 |
| tmin | 6155616 | 258 | 0.004 |
| ur | 6028350 | 1111 | 0.018 |

## Valores horários removidos por regra

| regra | precip | pressao | tmax | tmin | ur |
|---|---|---|---|---|---|
| R1 faixa física | 0 | 0 | 0 | 0 | 0 |
| R2 Tmín > Tmáx na mesma hora | 0 | 0 | 1 | 1 | 0 |
| R3 pico isolado | 0 | 124 | 10 | 12 | 0 |
| R4 zero falso | 0 | 0 | 0 | 5 | 0 |
| R5 congelamento simultâneo | 0 | 318 | 154 | 154 | 318 |
| R6 valor repetido | 0 | 132 | 25 | 86 | 793 |
| R7 pluviômetro parado | 25481 | 0 | 0 | 0 | 0 |

## Valores horários removidos por regra e pasta

| regra | la_nina | neutro | forte | fraco | 2026 |
|---|---|---|---|---|---|
| R2 Tmín > Tmáx na mesma hora | 0 | 0 | 0 | 0 | 2 |
| R3 pico isolado | 2 | 3 | 0 | 3 | 138 |
| R4 zero falso | 0 | 4 | 0 | 0 | 1 |
| R5 congelamento simultâneo | 0 | 0 | 0 | 0 | 944 |
| R6 valor repetido | 252 | 282 | 163 | 114 | 225 |
| R7 pluviômetro parado | 11995 | 4553 | 3925 | 2217 | 2791 |

## Sequências longas de chuva zero (R7)

- Avaliadas (≥ 15 dias seguidos com 0,0 mm): **419**
- Removidas (todas as vizinhas a até 75 km com ≥ 50 mm no período): **35**
- Mantidas: **384** (seca real ou sem vizinhas para comparar)

Lista completa: `chuva_sequencias_zero_avaliadas.csv`.

## Coerência diária

Dias com Tmáx < Tmín (os dois valores removidos): **0**

## Base diária final (janela de cada evento)

Dias-estação com valor válido em cada variável:

| evento | estacoes | dias_estacao | precip | tmax | tmin | ur | pressao |
|---|---|---|---|---|---|---|---|
| 2010/11 | 78 | 27812 | 24228 | 25711 | 25711 | 25579 | 25720 |
| 2013/14 | 81 | 29385 | 26164 | 27550 | 27547 | 27130 | 27581 |
| 2015/16 | 86 | 30134 | 24130 | 26567 | 26564 | 25961 | 26639 |
| 2018/19 | 94 | 33426 | 29020 | 30434 | 30437 | 28358 | 30496 |
| 2026/27 | 147 | 22491 | 11648 | 15221 | 15315 | 14475 | 15495 |
