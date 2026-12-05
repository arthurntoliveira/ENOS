# Fontes dos dados brutos

Todos os arquivos desta pasta são cópias originais, **sem nenhuma edição**. A descrição completa da etapa está em `docs/02_dados_brutos/DADOS_BRUTOS.md`.

## Dados meteorológicos: INMET

| Item | Valor |
|---|---|
| Fonte | Instituto Nacional de Meteorologia (INMET), dados históricos anuais das estações automáticas |
| URL | <https://portal.inmet.gov.br/dadoshistoricos> (um arquivo `.zip` por ano) |
| Recorte | Região Sul (PR, SC e RS): só os arquivos `INMET_S_*` de cada `.zip`, sem renomear |
| Anos | 2010 e 2011 (`la_nina/`), 2013 e 2014 (`neutro/`), 2015 e 2016 (`forte/`), 2018 e 2019 (`fraco/`), 2026 (`2026/`, até 30/11/2026) |
| Arquivos | 821 CSVs horários, um por estação e por ano (150 estações) |
| Data de referência do download | **17/11/2026** para 2013, 2014, 2015, 2016, 2018 e 2019 (alguns arquivos foram baixados antes; até essa data o portal não havia publicado atualizações). **02/12/2026** para 2010 e 2011, baixados pela equipe. **05/12/2026** para 2026 (atualização com novembro; a versão anterior, até 31/10/2026 e baixada em 17/11/2026, está no histórico do git, commit `49d0e08`) |

Para 2026, os meses seguintes a novembro precisam ser baixados de novo quando o INMET os publicar. Antes de substituir os arquivos, guardar a versão anterior e atualizar a data aqui.

## Índices do ENOS: NOAA

Arquivos originais do Climate Prediction Center (CPC) da NOAA.

| Arquivo | Índice | URL | Acesso | SHA-256 |
|---|---|---|---|---|
| `indices_enos/RONI.ascii.txt` | RONI (Relative Oceanic Niño Index), índice **oficial** da NOAA desde 01/02/2026 | <https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt> | 05/12/2026 | `76ABD371C18128CDB89E3FD2111AB112D76B0272D0B02209D1AFAE39769DE61C` |
| `indices_enos/ONI.ascii.txt` | ONI (Oceanic Niño Index), índice tradicional, mantido pela NOAA para continuidade | <https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt> | 05/12/2026 | `437ECB9A1775E8954A4CB88ABBF52D6F436077B0E3799C637228D364768C14E8` |

O SHA-256 permite conferir se o arquivo continua idêntico ao baixado. No PowerShell: `Get-FileHash <arquivo>`.

### Formato dos índices

- Uma linha por trimestre móvel. `SEAS` é o trimestre, identificado pelas iniciais dos meses (DJF = dez–jan–fev, centrado em janeiro). `YR` é o ano do mês central.
- `indices_enos/RONI.ascii.txt`: `SEAS YR ANOM`, onde `ANOM` é o RONI em °C.
- `indices_enos/ONI.ascii.txt`: `SEAS YR TOTAL ANOM`, onde `TOTAL` é a temperatura média do Niño 3.4 e `ANOM` é o ONI em °C.
- Os dois arquivos vão de DJF 1950 até **SON 2026**, o último trimestre publicado no acesso. A atualização de 05/12/2026 só acrescentou SON/2026; os valores anteriores ficaram iguais.

## Referências

- INSTITUTO NACIONAL DE METEOROLOGIA (INMET). *Dados históricos anuais das estações automáticas*. <https://portal.inmet.gov.br/dadoshistoricos>. Data de referência do download: 17 nov. 2026 (2013 a 2016, 2018 e 2019), 02 dez. 2026 (2010 e 2011) e 05 dez. 2026 (2026).
- NOAA/NWS. *Public Information Statement 26-05: Implementing a Relative Oceanic Niño Index effective February 1, 2026*. 13 jan. 2026. <https://weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf>. Cópia e detalhes: `docs/referencias/NOAA_NWS_2026a_PNS_26-05_RONI/`.
- L'Heureux, M. L. et al. A Relative Sea Surface Temperature Index for Classifying ENSO Events in a Changing Climate. *Journal of Climate*, 37(4), 1197–1211, 2024. doi:10.1175/JCLI-D-23-0406.1. Detalhes: `docs/referencias/LHeureux_et_al_2024_RONI_Journal_of_Climate/`.
