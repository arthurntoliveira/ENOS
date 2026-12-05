# Etapa 5 — Limpeza para o ReduzLab: preparação dos arquivos de entrada

> Transforma a base final da etapa 4 (`base_analise.csv`) nos **arquivos de entrada** do ReduzLab, a plataforma de redução de dimensionalidade usada no estudo.
> Nenhum valor é recalculado nem alterado: esta etapa só **escolhe colunas e linhas**.
> Script: `scripts/limpeza_reduzlab.py`. Saídas: `dados_processados/limpeza_reduzlab/`.
> Esta etapa só **prepara** os dados. A análise propriamente dita (rodar a redução de dimensionalidade e interpretar os gráficos) fica para a etapa seguinte; as seções 6 e 11 registram o que ela precisa respeitar.

---

## 1. Caminho dos dados nesta etapa

```
base_analise.csv (etapa 4) — 1 664 linhas, 19 colunas, 5 eventos
  │
  ├─ 1. só os meses em que 2026/27 tem dados (junho a outubro) .... seção 4
  ├─ 2. duas versões: todas as estações / mesmas estações ......... seção 5
  └─ 3. só 6 colunas: classe + 5 anomalias ........................ seção 3
  │
  ▼
entrada_reduzlab.csv                  (638 linhas)
entrada_reduzlab_mesmas_estacoes.csv  (180 linhas)
```

## 2. Por que a base da etapa 4 não pode ir direto para o ReduzLab

A explicação está no código da própria plataforma (`app/core/data_processor.py`). Ao rodar qualquer algoritmo, o ReduzLab:

1. separa a coluna escolhida como **coluna alvo** (o rótulo);
2. usa como variável **todas as outras colunas numéricas** do arquivo;
3. padroniza essas variáveis (se pedido) e roda o algoritmo.

Ou seja, qualquer coluna numérica que estiver no arquivo **entra no cálculo**. A `base_analise.csv` tem 7 colunas numéricas além das 5 anomalias (latitude, longitude, altitude, ano, mês, RONI e ONI), e todas elas distorceriam o resultado (seção 3). Por isso foi preciso gerar um arquivo só com o que deve entrar.

**O papel da coluna alvo.** Nos algoritmos **não supervisionados** usados no estudo (PCA e Isomap), a coluna alvo **não entra no cálculo das coordenadas**: o algoritmo decide onde fica cada ponto olhando só para as variáveis. A classe serve para **pintar** os pontos no gráfico e para as métricas de agrupamento que a plataforma calcula depois da projeção (silhueta e Davies-Bouldin). É isso que permite perguntar "de qual grupo 2026 se aproxima" sem dar a resposta ao método. Os algoritmos **supervisionados** do ReduzLab (LDA e NCA) funcionam de outro jeito e não foram usados (seção 6.3).

## 3. Quais colunas ficam e por quê

| Coluna | Fica? | Motivo |
|---|---|---|
| `classe` | **Sim, como coluna alvo** | Pinta os pontos: la nina, neutro, fraco, forte ou "em estudo" (2026/27). Não entra no cálculo das coordenadas (seção 2) |
| `anom_chuva_mm_dia`, `anom_tmax_c`, `anom_tmin_c`, `anom_ur_pct`, `anom_pressao_hpa` | **Sim, como variáveis** | São a medida do comportamento do clima em cada estação e mês (etapa 4, seções 5 e 6) |
| `roni`, `oni` | Não | Dizem qual é o evento. Como variável, aproximariam os pontos pelo valor do índice, e o resultado seria **circular** (etapa 4, seção 2). Além disso, estão vazias em outubro de 2026 |
| `ano` | Não | Separa os eventos sozinha (2010 ≠ 2013 ≠ 2015 ≠ 2018 ≠ 2026), sem dizer nada sobre o clima |
| `latitude`, `longitude`, `altitude` | Não | Agrupariam os pontos por **lugar**. As anomalias já tiram a diferença entre lugares (cada estação é comparada com a própria normal) |
| `mes` | Não | Agruparia os pontos por **época do ano**. As anomalias já tiram o ciclo anual (cada mês é comparado com a normal do mesmo mês) |
| `evento`, `codigo`, `estacao`, `uf`, `trimestre` | Não | Texto de identificação. O ReduzLab ignoraria, mas ficariam poluindo o arquivo |
| `comparavel_2026` | Não | Só serve para o filtro da seção 4. Depois do filtro, vale `True` em todas as linhas |

As colunas retiradas **não se perdem**: continuam na `base_analise.csv` e podem ser recuperadas para cada ponto (seção 7).

Exemplo real, Porto Alegre (A801) em junho:

| classe | anom_chuva_mm_dia | anom_tmax_c | anom_tmin_c | anom_ur_pct | anom_pressao_hpa |
|---|---|---|---|---|---|
| la nina | 2,28 | 0,38 | 0,51 | −4,3 | 0,9 |
| neutro | −1,07 | −0,42 | 0,24 | 0,1 | −1,1 |
| forte | 0,65 | 1,50 | 0,87 | −1,8 | 0,6 |
| fraco | 0,41 | −1,08 | −1,12 | 1,7 | 0,5 |
| em estudo | −3,75 | −1,54 | −0,45 | 1,9 | 1,3 |

Cada linha vira **um ponto** no gráfico do ReduzLab. O exemplo também mostra que um ponto isolado não resume o evento: em Porto Alegre, junho de 2010 foi chuvoso, embora a La Niña, em média, tenha sido seca de junho a outubro (etapa 4, seção 8.3).

**Por que "la nina" sem acento:** o arquivo é lido por outros programas (o ReduzLab e o navegador que desenha o gráfico). Sem acento, não há risco de o nome aparecer com caracteres trocados por diferença de codificação.

## 4. Quais linhas ficam: só junho a outubro

Ficam só as linhas com `comparavel_2026 = True`, isto é, os meses em que 2026/27 já tem dados publicados (hoje, **junho a outubro**). A regra vale para **todos** os eventos, inclusive a La Niña.

**Por que:** os eventos de referência e a La Niña têm 12 meses, e 2026/27 só tem 5. Se os outros 7 meses entrassem, esses eventos teriam pontos de verão e outono que 2026 não tem como ter. Qualquer diferença que aparecesse nesses meses seria uma diferença **de cobertura**, e não de clima, e não ajudaria a responder de qual evento 2026 se aproxima.

Quando o INMET publicar novembro de 2026 em diante, a etapa 4 marca os novos meses como `comparavel_2026 = True` e esta etapa passa a incluí-los sozinha (seção 10).

## 5. Duas versões da entrada

### 5.1 Por que duas versões

Na versão completa, os eventos **não têm as mesmas estações**:

| | Eventos de referência (cada um) | La Niña 2010/11 | 2026/27 |
|---|---|---|---|
| Estações | 50 (RS 25, PR 13, SC 12) | 42 (RS 23, SC 12, PR 7) | 19 (RS 15, PR 3, SC 1) |
| Linhas | 157 | 120 | 47 |

2026 está concentrado no RS. Se o RS tiver tido um comportamento diferente de PR e SC, os pontos de 2026 podem parecer diferentes dos outros só por causa **de onde** estão as estações, e não por causa do evento.

Para controlar isso, foi gerada uma segunda versão em que **todos os eventos têm exatamente as mesmas estações nos mesmos meses**. Se as duas versões apontarem para a mesma conclusão, ela não depende da composição da rede. Se apontarem para conclusões diferentes, isso precisa ser investigado e relatado.

### 5.2 Como cada versão é montada

| Versão | Arquivo | Regra |
|---|---|---|
| Completa | `entrada_reduzlab.csv` | Todas as linhas de junho a outubro |
| Mesmas estações | `entrada_reduzlab_mesmas_estacoes.csv` | Só as combinações **estação + mês** que existem nos **5 eventos** |

A versão "mesmas estações" usa **estação + mês**, e não só a estação, porque nem todo evento tem todos os meses de cada estação. Exemplo: se Porto Alegre tem junho em 2026 mas não tem julho, o julho de Porto Alegre sai de todos os eventos. Assim cada evento fica com os mesmos lugares e as mesmas épocas do ano.

Os 3 eventos de referência sempre têm as mesmas combinações, porque a normal exige o mês válido nos três (etapa 4, seção 6.1). Na prática, a regra fica com as combinações de 2026/27 que também existem na La Niña. O script confere que cada combinação aparece exatamente uma vez em cada um dos 5 eventos.

**Efeito da inclusão da La Niña nesta versão:** antes dela, a versão tinha as 47 combinações de 2026 (188 linhas). Com a exigência dos 5 eventos, ficam **36** (180 linhas). As 11 que saem são de estações e meses sem dado válido em 2010/11: Teutônia (5 meses; sem arquivo de 2010 nem de 2011), Dois Vizinhos (3: julho, setembro e outubro) e Marechal Cândido Rondon (2: julho e outubro), por falhas em 2010, e São Mateus do Sul (1: outubro), fundada só em abril de 2011. Foi mantida a exigência dos 5 eventos porque o objetivo desta versão é justamente a composição **idêntica**; a versão completa continua com as 47 linhas de 2026.

### 5.3 Resultado

| | Versão completa | Versão mesmas estações |
|---|---|---|
| Linhas | **638** | **180** |
| la nina / neutro / forte / fraco / em estudo | 120 / 157 / 157 / 157 / 47 | 36 / 36 / 36 / 36 / 36 |
| Estações | 50 (RS 25, PR 13, SC 12) | 16 (RS 14, PR 1, SC 1) |
| Linhas por mês (jun, jul, ago, set, out) | 94, 104, 133, 145, 162 | 30, 10, 45, 45, 50 |

Na versão completa, cada mês tem a mesma quantidade de linhas nos três eventos de referência (etapa 4, seção 8.1). Na versão mesmas estações, isso vale para os cinco eventos. Julho tem poucas linhas na versão mesmas estações (2 por evento) por causa da falha geral de julho de 2026 (etapa 2, seção 5.3).

## 6. Como usar no ReduzLab

### 6.1 Configuração

| Campo | Valor | Motivo |
|---|---|---|
| Arquivo | `entrada_reduzlab.csv` ou `entrada_reduzlab_mesmas_estacoes.csv` | Rodar as duas versões com os mesmos parâmetros (seção 5.1) |
| Coluna alvo (*Target Column*) | `classe` | Pinta os pontos pelos 5 grupos |
| Amostragem (*sample rate*) | **100 %** | Abaixo de 100 % o ReduzLab sorteia uma parte das linhas. Com só 47 linhas de 2026, perder pontos enfraqueceria a comparação |
| Padronização (*scaler*) | **`standard`** | Ver seção 6.2 |
| Dimensão (*Output Dimension*) | **2** | Gráfico no plano |
| Parâmetros do Isomap | **10 vizinhos**, métrica `minkowski` (euclidiana), `eigen_solver` e `path_method` em `auto` (padrões da plataforma) | Ver seção 6.4 |

### 6.2 Por que padronizar

As 5 anomalias têm unidades e espalhamentos diferentes. Desvio padrão de cada uma na versão completa:

| Chuva (mm/dia) | Tmáx (°C) | Tmín (°C) | Umidade (pontos %) | Pressão (hPa) |
|---|---|---|---|---|
| 2,83 | 1,32 | 1,36 | 3,71 | 0,98 |

Sem padronização, os algoritmos dão mais peso a quem varia mais em números absolutos: a umidade valeria quase 4 vezes a pressão só por causa da unidade. A padronização `standard` (média 0 e desvio padrão 1 em cada variável) dá **o mesmo peso às 5 variáveis**.

A padronização é calculada pelo ReduzLab com **todas as linhas do arquivo**, incluindo as da La Niña e de 2026. Na versão completa, 2026 é minoria (47 de 638), e a média e o desvio padrão vêm principalmente dos outros eventos. Na versão mesmas estações, cada evento pesa um quinto.

### 6.3 Quais algoritmos usar

| Algoritmo no ReduzLab | Tipo | Usar? |
|---|---|---|
| PCA | não supervisionado, linear | **Sim, método principal**. É o mais fácil de interpretar: mostra quanto cada variável pesa em cada eixo |
| Isomap | não supervisionado, não linear | **Sim**, para conferir se a conclusão do PCA depende da hipótese de linearidade |
| KPCA | não supervisionado | **Não**. Com o kernel padrão (`linear`), dá o mesmo resultado do PCA; com kernel não linear, depende de um parâmetro (`gamma`) sem critério objetivo de escolha |
| t-SNE, LLE | não supervisionados, não lineares | **Não**. Priorizam a estrutura local dos dados, e a pergunta do estudo depende da distância entre os grupos |
| LDA, NCA | **supervisionados** | **Não** |

**Decisão da equipe (04/12/2026):** a análise usa só o PCA e o Isomap. O t-SNE chegou a ser rodado, mas foi descartado porque não seria útil na análise: ele prioriza a estrutura local dos dados, enquanto o Isomap modela principalmente as grandes distâncias geodésicas (van der Maaten e Hinton, 2008, p. 2580 e 2598).

**Por que LDA e NCA não foram usados:** esses métodos usam a coluna alvo **no cálculo**. Eles procuram justamente os eixos que **mais separam as classes informadas**. Com eles, os grupos sairiam separados porque o método foi instruído a separá-los, e não porque os dados são diferentes. Além disso, tratariam "em estudo" como uma classe própria e a afastariam das outras de propósito, o que é o contrário da pergunta do estudo (de qual grupo 2026 se aproxima).

### 6.4 Reprodutibilidade

- O PCA e o Isomap são determinísticos: dão sempre o mesmo resultado com os mesmos dados e parâmetros. Não há semente a fixar.
- O ReduzLab não grava os parâmetros no HTML do gráfico. Por isso eles estão anotados na seção 6.1 e no `README.md`.
- Os gráficos `graficos/PCA.html` e `graficos/Isomap.html` foram reproduzidos fora da plataforma (scikit-learn, mesma padronização e mesmos parâmetros): as coordenadas de todos os pontos coincidem com as dos gráficos.

## 7. Como saber de qual estação e mês é cada ponto

Os arquivos de entrada só têm a classe e as anomalias. Para identificar um ponto (por exemplo, para descobrir que um ponto isolado é "Rio Grande, setembro de 2026"):

- as linhas estão **na mesma ordem** da `base_analise.csv` (La Niña primeiro, depois 2013/14, 2015/16, 2018/19 e 2026/27);
- basta aplicar nela os mesmos filtros do script (função `selecionar` em `scripts/limpeza_reduzlab.py`). A linha *n* do arquivo de entrada é a linha *n* do resultado.

Isso permite, depois, verificar se os pontos se agrupam por estado, por mês ou por estação, usando as colunas que ficaram de fora.

## 8. Conferências feitas

| Conferência | Resultado |
|---|---|
| Valores dos arquivos de entrada iguais aos da `base_analise.csv`, na mesma ordem | Idênticos (nenhum valor alterado) |
| Linhas que já existiam antes da La Niña (518 da versão completa) | Idênticas e na mesma ordem relativa |
| Anomalias vazias | Nenhuma |
| Linhas repetidas (evento, estação, ano, mês) | Nenhuma |
| Versão mesmas estações: cada estação + mês aparece uma vez em cada um dos 5 eventos | Sim (o script para com erro se não valer) |
| Leitura pelo próprio código do ReduzLab (`validate_dataframe` e `process_data_for_reduction`), com coluna alvo `classe`, 100 % e `standard` | Sem valores vazios; as variáveis usadas são **exatamente as 5 anomalias**; depois da padronização, média 0 e desvio padrão 1 |

A última conferência foi feita fora do repositório, chamando as funções do ReduzLab diretamente, e não deixou arquivos.

## 9. Arquivos gerados em `dados_processados/limpeza_reduzlab/`

| Arquivo | Conteúdo |
|---|---|
| `entrada_reduzlab.csv` | Versão completa: 638 linhas × 6 colunas |
| `entrada_reduzlab_mesmas_estacoes.csv` | Versão com as mesmas estações e meses nos 5 eventos: 180 linhas × 6 colunas |

Formato: CSV separado por vírgula, ponto como separador decimal, primeira linha com o nome das colunas. É o formato que o ReduzLab lê (`pd.read_csv` com as opções padrão).

## 10. Como reproduzir

```
python scripts/limpeza_reduzlab.py
```

Requer Python 3 com `pandas`. Lê `dados_processados/montagem_base/base_analise.csv` e reescreve os dois arquivos em `dados_processados/limpeza_reduzlab/`. Leva poucos segundos e mostra na tela as contagens da seção 5.3.

**Quando houver dados novos de 2026:** rodar `scripts/limpeza.py`, depois `scripts/montagem_base.py` e por fim este script. Os meses novos entram sozinhos nas duas versões.

**Inclusão da La Niña (02/12/2026):** a única mudança no script foi a regra da versão "mesmas estações", que passou a exigir a combinação estação + mês em **todos** os eventos presentes, em vez de partir só das combinações de 2026 (seção 5.2).

## 11. Cuidados para a interpretação (etapa seguinte)

1. **Os pontos não são independentes.** A mesma estação aparece em vários eventos, e estações vizinhas sofrem o mesmo tempo. Uma nuvem com 157 pontos não equivale a 157 observações independentes. A comparação deve ser lida pelo **posicionamento dos grupos**, e não pela quantidade de pontos.
2. **2026/27 tem poucos pontos** (47) e está concentrado no RS. Por isso a versão mesmas estações deve sempre ser comparada com a completa (seção 5.1).
3. **As anomalias são em relação à média dos 3 eventos de referência** (etapa 4, seção 6). Nos eventos de referência, elas somam zero em cada estação e mês. Por isso esses três grupos ficam, por construção, espalhados em volta de um mesmo centro, e o que importa é **a direção** em que cada um se afasta desse centro e de qual deles 2026 fica mais perto.
4. **A La Niña e 2026 não ajudam a calcular a normal**, então podem parecer mais espalhados que os eventos de referência só por causa da conta (etapa 4, seção 6.4). Nos dados atuais o efeito não aparece de forma clara, mas a comparação deve usar **a posição e a direção** dos grupos, e não o tamanho das nuvens.
5. **A La Niña é um contraste, não uma resposta.** 2026/27 já é um El Niño; a La Niña serve para mostrar qual direção do gráfico corresponde a "mais La Niña" (etapa 1, seção 6.6). Ela vem de um ano anterior à normal (2010/11), e isso pode afetar um pouco as temperaturas (etapa 4, limitação 7).
6. **A comparação vale só para junho a outubro.** Os outros eventos também têm os meses de novembro a maio, que ainda não podem ser comparados com 2026. A conclusão deve ser revista quando os meses seguintes de 2026 forem publicados.
7. **A redução de dimensionalidade mostra semelhança, não causa.** Se 2026 ficar perto de um grupo, isso indica que o comportamento das 5 variáveis foi parecido, e não que o evento terá a mesma intensidade.
