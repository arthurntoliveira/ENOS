# Zahumenský (2004): controle de qualidade de estações automáticas (OMM)

## Identificação

| Campo | Informação |
|---|---|
| Título | Guidelines on Quality Control Procedures for Data from Automatic Weather Stations |
| Autor | Igor Zahumenský (Eslováquia) |
| Instituição | World Meteorological Organization (WMO / OMM), Commission for Basic Systems, Expert Team on Requirements for Data from Automatic Weather Stations, terceira sessão (Genebra, 28/06 a 02/07/2004) |
| Identificador | CBS/OPAG-IOS/ET AWS-3/Doc. 4(1), de 25/05/2004 |
| Tipo | Documento de trabalho de reunião técnica, 9 páginas, em inglês. Marcado como "Distr.: RESTRICTED" (distribuição restrita aos participantes na época), hoje disponível publicamente no site antigo da OMM |

## De onde veio

| Campo | Informação |
|---|---|
| Endereço do arquivo | <https://old.wmo.int/extranet/pages/prog/www/OSY/Meetings/ET-AWS3/Doc4(1).pdf> |
| Data do download | 02/12/2026 |
| Como foi encontrado | Busca pelos limites de plausibilidade recomendados pela OMM para estações automáticas |

## Arquivo nesta pasta

| Campo | Informação |
|---|---|
| Nome | `WMO_Zahumensky_2004_QC_Estacoes_Automaticas.pdf` (renomeado; o original se chama `Doc4(1).pdf`) |
| Tamanho | 79 291 bytes |
| SHA-256 | `9431D14280FB9DCB6E1AEA7AFA902CC461220BBFBFA4F6A2A5C4417585C53372` |
| Data de criação gravada no PDF | 26/05/2004 |

## Como citar (ABNT)

ZAHUMENSKÝ, I. *Guidelines on Quality Control Procedures for Data from Automatic Weather Stations*. Geneva: World Meteorological Organization, 2004. (CBS/OPAG-IOS/ET AWS-3/Doc. 4(1)). Disponível em: <https://old.wmo.int/extranet/pages/prog/www/OSY/Meetings/ET-AWS3/Doc4(1).pdf>. Acesso em: 02 dez. 2026.

## O que o estudo usa deste documento

| Página | O que diz | Onde é usado |
|---|---|---|
| p. 6 | Limites de plausibilidade: temperatura do ar de −80 a +60 °C; umidade de 0 a 100 %; pressão ao nível da estação de 500 a 1 100 hPa | Etapa 3, regra R1 |
| p. 7–8 | Testes de consistência interna entre variáveis medidas ao mesmo tempo | Etapa 3, regra R2 |
| p. 6–7 | Testes de persistência (valor que não varia) para detectar sensor travado | Etapa 3, regras R5 e R6 (os limites usados no estudo são outros, ver LIMPEZA.md) |

## Observações

- O documento trata só do controle de **uma estação isolada**: "spatial QC is beyond the scope of the document" (p. 3). As comparações entre estações vizinhas deste estudo se apoiam em Andrade et al. (2025) e na OMM (1989).
- Os limites de persistência do documento valem para dados de **1 minuto** (ex.: pressão variando menos de 0,1 hPa em 60 minutos). Por isso eles não foram copiados para os dados **horários** do INMET.
