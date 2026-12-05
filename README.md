# El Niño 2026/27 no Sul do Brasil: comparação com eventos anteriores por redução de dimensionalidade

**Pergunta do estudo:** usando dados das estações meteorológicas automáticas do INMET no Sul do Brasil (PR, SC e RS) e algoritmos de redução de dimensionalidade, verificar de qual padrão o **El Niño de 2026/27** mais se aproxima: de um ano **neutro**, de um **El Niño fraco** ou de um **El Niño forte**.

Este repositório reúne os dados originais, os scripts e a documentação de cada etapa, para que qualquer pessoa possa refazer todo o caminho, do arquivo bruto do INMET até a tabela usada na redução de dimensionalidade.

## Situação (05/12/2026)

| Etapa | Situação | Documentação |
|---|---|---|
| 1. Classificação dos eventos | Concluída | [`docs/01_classificacao/CLASSIFICACAO.md`](docs/01_classificacao/CLASSIFICACAO.md) |
| 2. Dados brutos | Concluída | [`docs/02_dados_brutos/DADOS_BRUTOS.md`](docs/02_dados_brutos/DADOS_BRUTOS.md) |
| 3. Limpeza | Concluída | [`docs/03_limpeza/LIMPEZA.md`](docs/03_limpeza/LIMPEZA.md) |
| 4. Montagem da base | Concluída | [`docs/04_montagem_base/MONTAGEM_BASE.md`](docs/04_montagem_base/MONTAGEM_BASE.md) |
| 5. Limpeza para o ReduzLab | Concluída | [`docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md`](docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md) |
| 6. Distância entre centroides (teste estatístico e gráficos) | Concluída | [`docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md`](docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md) |
| 7. Análise (redução de dimensionalidade e interpretação) | **Em andamento** | métodos definidos (PCA e Isomap; etapa 5, seção 6.3); gráficos da versão completa gerados em 05/12/2026 (`graficos/`); falta a versão mesmas estações |

Os dados de 2026 vão até **30/11/2026**, o último mês publicado pelo INMET na data do download (05/12/2026). Por isso, a comparação com os outros eventos usa, por enquanto, **só os meses de junho a novembro**.

## Eventos comparados

Classificação pelo RONI da NOAA (índice oficial desde 01/02/2026), com os limiares de intensidade do CPTEC/INPE. A justificativa completa está na etapa 1.

| Classe | Evento | Janela analisada | Pico do RONI | Papel no estudo |
|---|---|---|---|---|
| neutro | 2013/14 | jun/2013 – mai/2014 | −0,48 a 0,15 (sem episódio) | referência |
| fraco | 2018/19 | jun/2018 – mai/2019 | 0,82 | referência |
| forte | 2015/16 | jun/2015 – mai/2016 | 2,25 | referência |
| la nina | 2010/11 | jun/2010 – mai/2011 | −1,63 | contraste (fase oposta do ENOS) |
| em estudo | 2026/27 | jun/2026 – mai/2027 | 2,15 até SON/2026 | evento investigado |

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
│   ├── limpeza_reduzlab.py   etapa 5
│   ├── distancia_centroides.py  etapa 6 (números)
│   └── graficos_distancia.py    etapa 6 (gráficos)
├── graficos/                 gráficos do ReduzLab (PCA.html e ISOMAP.html, versão completa)
│   └── distancia_centroides/ gráficos da etapa 6 (PNG e PDF)
├── dados_processados/        tudo o que os scripts geram (pode ser apagado e refeito)
│   ├── limpeza/              base diária limpa, valores removidos e relatório
│   ├── montagem_base/        base mensal de anomalias (base_analise.csv) e relatório
│   ├── limpeza_reduzlab/     arquivos de entrada do ReduzLab
│   └── distancia_centroides/ distâncias entre temporadas, testes de permutação e relatório
└── docs/                     documentação de cada etapa e referências
    ├── 01_classificacao/ … 06_distancia_centroides/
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
| 1 | `python scripts/limpeza.py` | Dados horários do INMET → base diária limpa (etapa 3) | 2 a 3 min |
| 2 | `python scripts/montagem_base.py` | Base diária → tabela mensal de anomalias (etapa 4) | 15 a 20 s |
| 3 | `python scripts/limpeza_reduzlab.py` | Tabela mensal → arquivos de entrada do ReduzLab (etapa 5) | 1 s |
| 4 | `python scripts/distancia_centroides.py` | Entradas do ReduzLab → distância de 2026/27 a cada temporada, com testes (etapa 6) | 2 s |
| 5 | `python scripts/graficos_distancia.py` | Números da etapa 6 → 4 gráficos em `graficos/distancia_centroides/` (PNG e PDF) | 10 s |

Ao terminar, cada script mostra um resumo na tela. Os números esperados são:

```
limpeza.py           821 arquivos | 25393 valores horários removidos | 147658 linhas na base diária
montagem_base.py     4950 estação-mês | 3337 válidos | 425 normais | 1689 linhas na base de análise
limpeza_reduzlab.py  entrada_reduzlab.csv: 819 linhas, 56 estações
                     entrada_reduzlab_mesmas_estacoes.csv: 280 linhas, 24 estações
distancia_centroides.py  completa: 819 linhas | distância de 2026/27: neutro 1.422 | fraco 0.752 | forte 1.209 | la nina 1.911
                         mesmas_estacoes: 280 linhas | distância de 2026/27: neutro 1.326 | fraco 0.640 | forte 1.127 | la nina 2.045
graficos_distancia.py    4 gráficos (PNG e PDF) -> .../graficos/distancia_centroides
```

Os relatórios `dados_processados/limpeza/relatorio_limpeza.md` e `dados_processados/montagem_base/relatorio_montagem.md` são gerados pelos próprios scripts e trazem as contagens detalhadas. O `limpeza_reduzlab.py` também mostra as linhas por classe, as estações por UF e as linhas por mês (etapa 5, seção 5.3). O `distancia_centroides.py` grava `dados_processados/distancia_centroides/relatorio_distancias.md`, com todas as distâncias, testes e intervalos (etapa 6, seção 11); os sorteios usam semente fixa, e duas rodadas seguidas dão arquivos idênticos byte a byte. O `graficos_distancia.py` desenha esses números em 4 gráficos (etapa 6, seção 13).

**Conferência feita em 05/12/2026, com os dados até 30/11/2026:** os cinco scripts foram rodados numa cópia de `dados_brutos/` e `scripts/`, com Python 3.13 e um ambiente com só o `requirements.txt` instalado (pandas 2.3.2, numpy 2.3.2 e matplotlib 3.11.2, e as dependências deles). Os 18 arquivos de `dados_processados/` e os 8 gráficos de `graficos/distancia_centroides/` saíram idênticos byte a byte aos deste repositório. Conferências anteriores, com os dados até 31/10/2026: em 02/12/2026 (cópia limpa) e em 04/12/2026 (cópia limpa do último commit), sempre com só o `requirements.txt` instalado; os arquivos também saíram idênticos.

**Observação sobre fim de linha:** no Windows, o pandas grava os CSVs com fim de linha CRLF; no Linux e no macOS, com LF. Ao comparar arquivos gerados em sistemas diferentes, compare o conteúdo, e não os bytes. O `.gitattributes` impede o git de converter o fim de linha, para que os dados brutos continuem idênticos aos originais (e o SHA-256 de `dados_brutos/FONTES.md` continue conferindo).

### 3. Redução de dimensionalidade (ReduzLab)

A redução de dimensionalidade é feita no **ReduzLab**, uma aplicação web à parte (<https://github.com/joao-victor-costa-gomes/ReduzLab>), no commit `e3c10a8` (o código citado na etapa 5 é o desse commit). Os arquivos de entrada são os de `dados_processados/limpeza_reduzlab/`:

| Arquivo | Conteúdo |
|---|---|
| `entrada_reduzlab.csv` | versão completa: 819 linhas (estação × mês × evento, junho a novembro) |
| `entrada_reduzlab_mesmas_estacoes.csv` | mesmas estações e meses nos 5 eventos: 280 linhas |

Configuração (justificativa na etapa 5, seção 6):

| Campo | Valor |
|---|---|
| Coluna alvo (*Target Column*) | `classe` (não entra no cálculo das coordenadas; pinta os pontos e é usada nas métricas de silhueta e Davies-Bouldin que a plataforma calcula) |
| Amostragem (*sample rate*) | 100 % |
| Padronização (*scaler*) | `standard` (o padrão da plataforma é sem padronização) |
| Dimensão (*Output Dimension*) | 2 |
| Algoritmos | **PCA** (principal) e **Isomap** (conferência não linear; 10 vizinhos e demais parâmetros no padrão da plataforma). Decisão da equipe em 04/12/2026: KPCA, LLE, t-SNE, LDA e NCA não são usados (etapa 5, seção 6.3) |

Os gráficos da **versão completa** (`graficos/PCA.html` e `graficos/ISOMAP.html`) foram gerados em 05/12/2026 com essa configuração, a partir de `entrada_reduzlab.csv` (dados até 30/11/2026; 819 pontos: 198 neutro, 198 fraco, 198 forte, 153 La Niña e 72 em estudo). Conferência em 05/12/2026: repetindo a conta com o scikit-learn 1.9.1 (`StandardScaler` e depois `PCA` ou `Isomap` com 10 vizinhos), as coordenadas de todos os pontos coincidiram com as dos dois gráficos (maior diferença da ordem de 10⁻¹⁴, a menos do sinal de cada eixo, que é arbitrário). Os gráficos da versão mesmas estações ainda não foram gerados. O ReduzLab não grava os parâmetros dos algoritmos no arquivo do gráfico; por isso eles estão na tabela acima. Qualquer alteração local no ReduzLab (por exemplo, nas cores ou na ordem das classes na legenda, em `app/core/visualizer.py`) deve mexer só na aparência, sem efeito nas coordenadas dos pontos, e ser registrada aqui. As coordenadas podem ser conferidas fora da plataforma com o scikit-learn (etapa 5, seção 6.4).

## Quando o INMET publicar novos meses de 2026/27

Hoje os dados vão até novembro de 2026. Para incluir dezembro em diante:

1. Baixar o `.zip` de 2026 em <https://portal.inmet.gov.br/dadoshistoricos> e substituir os arquivos `INMET_S_*` de `dados_brutos/2026/` (guardando a versão anterior; o nome dos arquivos muda com a data final). Atualizar a data em `dados_brutos/FONTES.md`. A partir de janeiro de 2027, os arquivos vêm no `.zip` de 2027 e também ficam dentro de `dados_brutos/2026/`, a pasta do evento 2026/27 (a janela do evento vai até 31/05/2027 nos scripts), sem substituir os de 2026.
2. Se houver, atualizar também o RONI e o ONI em `dados_brutos/indices_enos/` (e o SHA-256 em `FONTES.md`).
3. Rodar os cinco scripts na ordem acima. Os meses novos entram sozinhos na base e nos arquivos do ReduzLab (como aconteceu com novembro de 2026, incluído em 05/12/2026).
4. Atualizar os números deste README e dos documentos das etapas, e refazer os gráficos.

## Fontes dos dados

- **INSTITUTO NACIONAL DE METEOROLOGIA (INMET).** *Dados históricos anuais das estações automáticas*. <https://portal.inmet.gov.br/dadoshistoricos>. Data de referência do download: 17 nov. 2026 (2013 a 2016, 2018 e 2019), 02 dez. 2026 (2010 e 2011) e 05 dez. 2026 (2026).
- **NOAA/CPC.** *RONI.ascii.txt* e *oni.ascii.txt*. <https://www.cpc.ncep.noaa.gov/data/indices/>. Acesso em: 05 dez. 2026 (dados até SON/2026).

Detalhes, SHA-256 e formato: [`dados_brutos/FONTES.md`](dados_brutos/FONTES.md). As demais referências (NOAA, CPTEC/INPE, OMM, Andrade et al., 2025, L'Heureux et al., 2024) estão em [`docs/referencias/`](docs/referencias/README.md), cada uma com o endereço exato, a data de acesso e os trechos usados. A referência sobre o t-SNE e o Isomap (van der Maaten e Hinton, 2008) e o código do ReduzLab estão citados na etapa 5, seção 12. As referências dos métodos estatísticos da etapa 6 (Anderson, 2001; Wilks, 1997; Livezey e Chen, 1983; Phipson e Smyth, 2010; Holm, 1979; Efron e Tibshirani, 1993) também estão em `docs/referencias/`.
