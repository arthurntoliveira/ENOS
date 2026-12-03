# Andrade et al. (2025): controle de qualidade de dados do INMET

## Identificação

| Campo | Informação |
|---|---|
| Título | Metodologia de Controle e Garantia de Qualidade de Dados Meteorológicos Medidos Observados com Foco no Cálculo da Evapotranspiração de Referência |
| Autores | Bruno Comini de Andrade; Pedro Miranda; Vinicius Siqueira; Fernando Fan; Rodrigo Paiva; Anderson Ruhoff (IPH/UFRGS); Morris Warren (ANA) |
| Evento | XXVI Simpósio Brasileiro de Recursos Hídricos (SBRH), Vitória (ES), 23 a 28 de novembro de 2025 |
| Editora | Associação Brasileira de Recursos Hídricos (ABRHidro) |
| ISSN | 2318-0358 |
| Tipo | Trabalho completo em anais de evento, 10 páginas, em português |

## De onde veio

| Campo | Informação |
|---|---|
| Endereço do arquivo | <https://files.abrhidro.org.br/Eventos/Trabalhos/248/XXVI-SBRH0441-1-20250623-153126.pdf> |
| Data do download | 02/12/2026 |
| Como foi encontrado | Busca na internet por trabalhos sobre controle de qualidade dos dados das estações automáticas do INMET |

## Arquivo nesta pasta

| Campo | Informação |
|---|---|
| Nome | `Andrade_et_al_2025_SBRH_Controle_Qualidade_INMET.pdf` (renomeado; o original se chama `XXVI-SBRH0441-1-20250623-153126.pdf`) |
| Tamanho | 1 354 906 bytes |
| SHA-256 | `FDB0A4308AA659DB4BD81DCAD9EDE905EC273D68DC631BCF19CFF7B1C4FAD397` |
| Data de criação gravada no PDF | 23/06/2025 |

O SHA-256 permite conferir se o arquivo continua idêntico ao baixado. No PowerShell: `Get-FileHash <arquivo>`.

## Como citar (ABNT)

ANDRADE, B. C. de; MIRANDA, P.; SIQUEIRA, V.; FAN, F.; PAIVA, R.; RUHOFF, A.; WARREN, M. Metodologia de controle e garantia de qualidade de dados meteorológicos medidos observados com foco no cálculo da evapotranspiração de referência. In: SIMPÓSIO BRASILEIRO DE RECURSOS HÍDRICOS, 26., 2025, Vitória. *Anais* [...]. [S.l.]: ABRHidro, 2025. ISSN 2318-0358. Disponível em: <https://files.abrhidro.org.br/Eventos/Trabalhos/248/XXVI-SBRH0441-1-20250623-153126.pdf>. Acesso em: 02 dez. 2026.

## O que o estudo usa deste documento

O trabalho aplica um controle de qualidade automático aos dados de 616 estações automáticas do INMET (2000 a 2024). Por tratar da **mesma rede de estações** deste estudo, ele foi usado como referência para vários limites.

| Página | O que diz | Onde é usado |
|---|---|---|
| p. 2 | Teste de meses duplicados (Durre et al., 2010) | Etapa 3, seção 2 |
| p. 3–4, Tabela 2 | Repetições de até 12 h de temperatura do ar podem ser reais; limite de 12 h para a temperatura do ar e de 24 h para o ponto de orvalho e o vento | Etapa 3, regra R6 |
| p. 5 | Falhas de até 4 h (noite) e 2 h (dia) preenchidas por interpolação na montagem dos dias | Etapa 3, seção 4 (comparação: aqui nada é interpolado) |
| p. 5–6, Tabela 6 | Incoerência Tmáx < Tmín no mesmo dia | Etapa 3, regras R2 e D1 |
| p. 6 | O teste de incoerências "é repetido até que elas não sejam mais encontradas"; o de outliers é "repetido iterativamente até que outliers não sejam mais identificados" | Etapa 4, seção 4.3 (repetição do teste da pressão) |
| p. 7 | Testes espaciais com vizinhas num raio de **75 km**, exigindo pelo menos 3 vizinhas | Etapa 3, regra R7; etapa 4, seção 4.3 |
| p. 9, Tabela 10 | Temperatura horária do INMET com ≈ 0,00 % de erros detectados | Etapa 3, seção 3 |
| p. 10 | Recomenda inspeção visual final das séries | Etapa 3, seção 9 |

## Observações

- O documento trata de **evapotranspiração** (radiação, temperatura, ponto de orvalho e vento). Ele **não** trata de pressão nem de chuva. Os limites dessas duas variáveis neste estudo são adaptações, e cada documento de etapa diz quando um limite foi adaptado.
- Os metadados do PDF trazem o título "Ethan Frome" e o autor "EW/LN/CB", herdados do modelo de Word usado pelo evento. Os dados corretos são os impressos na primeira página.
