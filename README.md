# El Niño 2026/27 no Sul do Brasil: comparação com eventos anteriores por redução de dimensionalidade

**Pergunta do estudo:** usando dados das estações meteorológicas automáticas do INMET no Sul do Brasil (PR, SC e RS) e algoritmos de redução de dimensionalidade, verificar de qual padrão o **El Niño de 2026/27** mais se aproxima: de um ano **neutro**, de um **El Niño fraco** ou de um **El Niño forte**.

Este repositório reúne os dados originais, os scripts e a documentação de cada etapa, para que qualquer pessoa possa refazer todo o caminho, do arquivo bruto do INMET até a tabela usada na redução de dimensionalidade.

## Situação (04/12/2026)

| Etapa | Situação | Documentação |
|---|---|---|
| 1. Classificação dos eventos | Concluída | [`docs/01_classificacao/CLASSIFICACAO.md`](docs/01_classificacao/CLASSIFICACAO.md) |
| 2. Dados brutos | Concluída | [`docs/02_dados_brutos/DADOS_BRUTOS.md`](docs/02_dados_brutos/DADOS_BRUTOS.md) |
| 3. Limpeza | Concluída | [`docs/03_limpeza/LIMPEZA.md`](docs/03_limpeza/LIMPEZA.md) |
| 4. Montagem da base | Concluída | [`docs/04_montagem_base/MONTAGEM_BASE.md`](docs/04_montagem_base/MONTAGEM_BASE.md) |
| 5. Limpeza para o ReduzLab | Concluída | [`docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md`](docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md) |
| 6. Análise (redução de dimensionalidade e interpretação) | **Em andamento** | métodos definidos (PCA e Isomap; etapa 5, seção 6.3); gráficos da versão completa em `graficos/`; gráficos da versão mesmas estações ainda não gerados |

Os dados de 2026 vão até **31/10/2026**, o último mês publicado pelo INMET na data do download. Por isso, a comparação com os outros eventos usa, por enquanto, **só os meses de junho a outubro**.

## Eventos comparados

Classificação pelo RONI da NOAA (índice oficial desde 01/02/2026), com os limiares de intensidade do CPTEC/INPE. A justificativa completa está na etapa 1.

| Classe | Evento | Janela analisada | Pico do RONI | Papel no estudo |
|---|---|---|---|---|
| neutro | 2013/14 | jun/2013 – mai/2014 | −0,48 a 0,15 (sem episódio) | referência |
| fraco | 2018/19 | jun/2018 – mai/2019 | 0,82 | referência |
| forte | 2015/16 | jun/2015 – mai/2016 | 2,25 | referência |
| la nina | 2010/11 | jun/2010 – mai/2011 | −1,63 | contraste (fase oposta do ENOS) |
| em estudo | 2026/27 | jun/2026 – mai/2027 | 2,01 até ASO/2026 | evento investigado |

Os três eventos de referência definem a média usada para calcular as anomalias. A La Niña e 2026/27 são comparados com essa média, sem entrar no cálculo dela (etapa 4, seção 6).

## Organização do repositório

```
ENOS/
├── README.md                 este arquivo
├── requirements.txt          dependências do Python (versões exatas)
├── dados_brutos/             arquivos originais, SEM nenhuma edição
│   ├── FONTES.md             origem, data de download e SHA-256 de cada dado
│   ├── la_nina/  neutro/  fraco/  forte/  2026/    CSVs horários do INMET (821 arquivos)
│   └── indices_enos/         RONI e ONI da NOAA
├── scripts/                  um script por etapa de processamento
│   ├── limpeza.py            etapa 3
│   ├── montagem_base.py      etapa 4
│   └── limpeza_reduzlab.py   etapa 5
├── dados_processados/        tudo o que os scripts geram (pode ser apagado e refeito)
│   ├── limpeza/              base diária limpa, valores removidos e relatório
│   ├── montagem_base/        base mensal de anomalias (base_analise.csv) e relatório
│   └── limpeza_reduzlab/     arquivos de entrada do ReduzLab
├── graficos/                 gráficos gerados no ReduzLab (HTML interativo): PCA e Isomap
└── docs/                     documentação de cada etapa e referências
    ├── 01_classificacao/ … 05_limpeza_reduzlab/
    └── referencias/          uma pasta por referência citada, com um FONTE.md e o PDF quando disponível
```

Os arquivos de `dados_brutos/` nunca são alterados. Toda transformação é feita pelos scripts, que leem de `dados_brutos/` e gravam em `dados_processados/`.

## Como reproduzir

### 1. Preparar o ambiente

Requer **Python 3.13** (versão usada no estudo) e cerca de 1 GB livre em disco.

```bash
git clone https://github.com/arthurntoliveira/ENOS.git
cd ENOS
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Rodar as etapas, nesta ordem

Os comandos são executados a partir da pasta `ENOS/`. Cada script lê as saídas do anterior.

| Ordem | Comando | O que faz | Tempo aproximado |
|---|---|---|---|
| 1 | `python scripts/limpeza.py` | Dados horários do INMET → base diária limpa (etapa 3) | 2 min |
| 2 | `python scripts/montagem_base.py` | Base diária → tabela mensal de anomalias (etapa 4) | 15 s |
| 3 | `python scripts/limpeza_reduzlab.py` | Tabela mensal → arquivos de entrada do ReduzLab (etapa 5) | segundos |

Ao terminar, cada script mostra um resumo na tela. Os números esperados são:

```
limpeza.py           821 arquivos | 27614 valores horários removidos | 143248 linhas na base diária
montagem_base.py     4803 estação-mês | 3255 válidos | 425 normais | 1664 linhas na base de análise
limpeza_reduzlab.py  entrada_reduzlab.csv: 638 linhas, 50 estações
                     entrada_reduzlab_mesmas_estacoes.csv: 180 linhas, 16 estações
```

Os relatórios `dados_processados/limpeza/relatorio_limpeza.md` e `dados_processados/montagem_base/relatorio_montagem.md` são gerados pelos próprios scripts e trazem as contagens detalhadas.

**Conferência feita em 02/12/2026:** todo o pipeline foi rodado do zero numa cópia limpa, com um ambiente Python que só tinha o `requirements.txt` instalado. Os arquivos gerados ficaram idênticos aos deste repositório. A conferência foi refeita em 04/12/2026 (cópia limpa do último commit, Python 3.13 e só o `requirements.txt`): os 13 arquivos de `dados_processados/` saíram idênticos byte a byte.

**Observação sobre fim de linha:** no Windows, o pandas grava os CSVs com fim de linha CRLF; no Linux e no macOS, com LF. Ao comparar arquivos gerados em sistemas diferentes, compare o conteúdo, e não os bytes. O `.gitattributes` impede o git de converter o fim de linha, para que os dados brutos continuem idênticos aos originais (e o SHA-256 de `dados_brutos/FONTES.md` continue conferindo).

### 3. Redução de dimensionalidade (ReduzLab)

A redução de dimensionalidade é feita no **ReduzLab**, uma aplicação web à parte (<https://github.com/joao-victor-costa-gomes/ReduzLab>). Os arquivos de entrada são os de `dados_processados/limpeza_reduzlab/`:

| Arquivo | Conteúdo |
|---|---|
| `entrada_reduzlab.csv` | versão completa: 638 linhas (estação × mês × evento, junho a outubro) |
| `entrada_reduzlab_mesmas_estacoes.csv` | mesmas estações e meses nos 5 eventos: 180 linhas |

Configuração (justificativa na etapa 5, seção 6):

| Campo | Valor |
|---|---|
| Coluna alvo (*Target Column*) | `classe` (não entra no cálculo das coordenadas; pinta os pontos e é usada nas métricas de silhueta e Davies-Bouldin que a plataforma calcula) |
| Amostragem (*sample rate*) | 100 % |
| Padronização (*scaler*) | `standard` |
| Dimensão (*Output Dimension*) | 2 |
| Algoritmos | **PCA** (principal) e **Isomap** (conferência não linear; 10 vizinhos e demais parâmetros no padrão da plataforma). Decisão da equipe em 04/12/2026: KPCA, LLE, t-SNE, LDA e NCA não são usados (etapa 5, seção 6.3) |

Os gráficos em `graficos/` (`PCA.html` e `Isomap.html`) foram gerados com a versão completa (`entrada_reduzlab.csv`) e essa configuração. Os dois gráficos foram conferidos por fora do ReduzLab (scikit-learn 1.9.1, mesma padronização e mesmos parâmetros): as coordenadas de todos os pontos coincidem com as dos gráficos. O ReduzLab não grava os parâmetros dos algoritmos no HTML; por isso eles estão na tabela acima. O ReduzLab usado foi o do commit `e3c10a8`, com uma alteração local só na **aparência** dos gráficos (cores e ordem das classes na legenda, em `app/core/visualizer.py`), sem efeito nas coordenadas dos pontos. Abra os arquivos no navegador.

## Quando o INMET publicar novos meses de 2026

1. Baixar o `.zip` de 2026 em <https://portal.inmet.gov.br/dadoshistoricos> e substituir os arquivos `INMET_S_*` de `dados_brutos/2026/` (guardando a versão anterior). Atualizar a data em `dados_brutos/FONTES.md`.
2. Se houver, atualizar também o RONI e o ONI em `dados_brutos/indices_enos/` (e o SHA-256 em `FONTES.md`).
3. Rodar os três scripts na ordem acima. Os meses novos entram sozinhos na base e nos arquivos do ReduzLab.

## Fontes dos dados

- **INSTITUTO NACIONAL DE METEOROLOGIA (INMET).** *Dados históricos anuais das estações automáticas*. <https://portal.inmet.gov.br/dadoshistoricos>. Data de referência do download: 17 nov. 2026 (2013 a 2016, 2018, 2019 e 2026) e 02 dez. 2026 (2010 e 2011).
- **NOAA/CPC.** *RONI.ascii.txt* e *oni.ascii.txt*. <https://www.cpc.ncep.noaa.gov/data/indices/>. Acesso em: 02 dez. 2026.

Detalhes, SHA-256 e formato: [`dados_brutos/FONTES.md`](dados_brutos/FONTES.md). As demais referências (NOAA, CPTEC/INPE, OMM, Andrade et al., 2025, L'Heureux et al., 2024) estão em [`docs/referencias/`](docs/referencias/README.md), cada uma com o endereço exato, a data de acesso e os trechos usados.
