# Referências do estudo

Cada referência tem **uma pasta** com:

- o **documento** (PDF), quando foi possível guardar uma cópia;
- um **`FONTE.md`** dizendo de onde o documento veio (endereço exato e data do download), a citação em ABNT, o SHA-256 do arquivo e **o que o estudo usa dele** (página e etapa).

## Lista

| Pasta | Referência | Usada nas etapas | Tem PDF? |
|---|---|---|---|
| `NOAA_NWS_2026a_PNS_26-05_RONI/` | NOAA/NWS (2026a). Comunicado oficial: RONI vira o índice oficial em 01/02/2026 | 1 | Sim |
| `NOAA_NWS_2026b_Circular_Informativa_RONI/` | NOAA/NWS (2026b). Circular informativa sobre o RONI | 1 | Sim |
| `LHeureux_et_al_2024_RONI_Journal_of_Climate/` | L'Heureux et al. (2024). Artigo científico que estende e avalia o índice relativo (RONI) | 1 | **Não** (ver o `FONTE.md`) |
| `CPTEC_INPE_Ocorrencia_El_Nino/` | CPTEC/INPE (s.d.). Tabela de ocorrência do El Niño | 1 | Sim |
| `CPTEC_INPE_Ocorrencia_La_Nina/` | CPTEC/INPE (s.d.). Tabela de ocorrência da La Niña | 1 | Sim |
| `Zahumensky_2004_WMO_QC_Estacoes_Automaticas/` | Zahumenský (2004), OMM. Controle de qualidade de estações automáticas | 3 | Sim |
| `Andrade_et_al_2025_Controle_Qualidade_INMET/` | Andrade et al. (2025). Controle de qualidade dos dados do INMET | 3 e 4 | Sim |
| `WMO_1989_TD341_Normais_Mensais/` | OMM (1989), WMO-TD/No. 341. Cálculo de valores mensais e normais | 4 | Sim |
| `van_der_Maaten_Hinton_2008_t-SNE_JMLR/` | van der Maaten e Hinton (2008). Visualização de dados com o t-SNE | 5 | **Não** (o PDF foi lido, mas não guardado; ver o `FONTE.md`) |
| `Anderson_2001_PERMANOVA_Austral_Ecology/` | Anderson (2001). Análise de variância multivariada não paramétrica por permutação | 6 | **Não** (só o resumo foi lido) |
| `Wilks_1997_Testes_Reamostragem_Journal_of_Climate/` | Wilks (1997). Testes de reamostragem para campos autocorrelacionados | 6 | **Não** (só o resumo foi lido) |
| `Livezey_Chen_1983_Significancia_de_Campo_MWR/` | Livezey e Chen (1983). Significância de campo e dependência entre estações | 6 | **Não** (só o resumo foi lido) |
| `Phipson_Smyth_2010_P_valores_de_Permutacao/` | Phipson e Smyth (2010). Cálculo do p-valor de permutação | 6 | **Não** (só o resumo foi lido) |
| `Holm_1979_Testes_Multiplos_Scand_J_Stat/` | Holm (1979). Correção para comparações múltiplas | 6 | **Não** (só o resumo foi lido) |
| `Efron_Tibshirani_1993_Bootstrap/` | Efron e Tibshirani (1993). Livro sobre o bootstrap | 6 | **Não** (só os dados bibliográficos foram conferidos) |

## Fontes de dados

Os **dados** usados (arquivos horários do INMET e índices RONI e ONI da NOAA) não ficam aqui. A origem e a data de download de todos eles, e o SHA-256 dos arquivos de índice, estão em `dados_brutos/FONTES.md`. Os 821 arquivos do INMET não têm SHA-256 individual registrado.

## Citadas sem consulta direta

Estas obras aparecem nos documentos porque **outra referência** as cita. Elas não foram lidas neste estudo e não têm pasta:

- TRENBERTH, K. E. The Definition of El Niño. *Bulletin of the American Meteorological Society*, v. 78, n. 12, p. 2771–2777, 1997. Citada pelo CPTEC/INPE como base do seu método.
- DURRE, I.; MENNE, M. J.; GLEASON, B. E.; HOUSTON, T. G.; VOSE, R. S. Comprehensive Automated Quality Assurance of Daily Surface Observations. *Journal of Applied Meteorology and Climatology*, v. 49, n. 8, p. 1615–1633, 2010. Citada por Andrade et al. (2025).
