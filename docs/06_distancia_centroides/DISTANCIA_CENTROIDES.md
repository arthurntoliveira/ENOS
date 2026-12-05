# Etapa 6 — Distância entre centroides: de qual temporada 2026/27 está mais perto?

> Complementa os gráficos do ReduzLab (PCA e Isomap) com uma **medida numérica** e um **teste estatístico**: mede a distância entre o "centro" de 2026/27 e o "centro" de cada temporada de referência e verifica se essa distância é maior do que o acaso produziria.
> Usa exatamente as mesmas linhas e as mesmas 5 anomalias que vão para o ReduzLab (etapa 5). Nenhum valor é alterado.
> Scripts: `scripts/distancia_centroides.py` (números) e `scripts/graficos_distancia.py` (gráficos). Saídas: `dados_processados/distancia_centroides/` e `graficos/distancia_centroides/`.
> Esta etapa produz números; a **interpretação** fica para a análise dos resultados.
> Números deste documento: dados de 2026 até 30/11/2026 (junho a novembro), etapa criada em 05/12/2026.

---

## 1. Por que esta etapa existe

Os gráficos da PCA e do Isomap mostram **onde** os pontos de 2026/27 ficam em relação aos das outras temporadas, mas não respondem a duas perguntas:

1. **Quanto** 2026/27 está mais perto de uma temporada do que de outra?
2. Essa diferença é **real** ou poderia aparecer só por acaso, pela variação natural entre estações e meses?

O ReduzLab não faz testes estatísticos: ele projeta os dados e calcula métricas de agrupamento (silhueta e Davies-Bouldin; etapa 5, seção 2). Esta etapa faz essa parte fora da plataforma, com o mesmo Python das etapas anteriores (pandas e numpy; os gráficos usam também o matplotlib).

## 2. Caminho dos dados nesta etapa

```
base_analise.csv (etapa 4)
  │
  ├─ seleção da etapa 5 (importada do limpeza_reduzlab.py, não copiada) ... seção 3
  │    conferida linha a linha com os arquivos do ReduzLab
  ├─ padronização das 5 anomalias, igual à do ReduzLab ...................... seção 4.2
  ├─ distância entre o centroide de 2026/27 e o de cada temporada ........... seção 4
  ├─ testes de permutação (3 esquemas) ...................................... seção 5
  ├─ bootstrap por estação (intervalos de 95 %) ............................. seção 6
  └─ diferença por variável ................................................. seção 7
  │
  ▼
dados_processados/distancia_centroides/  (4 CSVs + relatorio_distancias.md)
```

## 3. Dados de entrada

As **duas versões** da etapa 5 (seção 5), com as mesmas linhas, na mesma ordem:

| Versão | Linhas | Estações | 2026/27 | Cada referência | La Niña | Papel nesta etapa |
|---|---|---|---|---|---|---|
| Completa | 819 | 56 | 72 | 198 | 153 | sensibilidade |
| Mesmas estações | 280 | 24 | 56 | 56 | 56 | **principal** |

**Por que a versão mesmas estações é a principal aqui.** Nela, cada combinação estação + mês aparece **exatamente uma vez em cada temporada** (etapa 5, seção 5.2). Assim, a diferença entre duas temporadas não pode vir de uma ter estações ou meses que a outra não tem, e cada linha de 2026/27 tem um "par" exato em cada referência. Isso permite o teste mais rigoroso (seção 5.3). Na versão completa, 2026/27 tem 29 estações, neutro, fraco e forte têm 56, e a La Niña, 46; a composição diferente da rede pode, sozinha, criar diferenças entre os centroides (etapa 5, seção 5.1).

**Como a seleção é garantida.** O script não refaz a regra da etapa 5: ele **importa** a função `selecionar` do `limpeza_reduzlab.py`. Assim, as duas etapas nunca divergem. Depois, confere que as linhas (classe e 5 anomalias) são idênticas, na mesma ordem, às dos arquivos `entrada_reduzlab*.csv`; se não forem, o script para.

## 4. A medida: distância entre centroides

### 4.1 A ideia

Cada temporada é uma **nuvem de pontos**: cada ponto é uma estação-mês, com 5 coordenadas (as 5 anomalias). O **centroide** de uma nuvem é o ponto médio dela: a média de cada uma das 5 anomalias. A distância entre o centroide de 2026/27 e o de cada temporada diz de qual temporada 2026/27 está mais perto **em média**.

**Por que não a menor distância entre pontos.** Uma alternativa seria procurar, para cada temporada, o ponto mais próximo de algum ponto de 2026/27. Isso não funciona bem aqui:

- as nuvens se sobrepõem (um mês seco ou úmido acontece em qualquer temporada), e quase sempre haveria algum ponto de cada temporada colado a algum ponto de 2026/27;
- a temporada com mais pontos levaria vantagem (mais chances de um ponto cair perto por acaso);
- um único valor atípico decidiria o resultado.

O centroide usa **todos** os pontos de cada temporada e responde à pergunta do estudo ("2026/27 se parece mais com qual temporada?") de forma direta.

### 4.2 Padronização

As 5 anomalias são padronizadas como no ReduzLab: em cada versão, cada coluna fica com média 0 e desvio padrão 1, calculados sobre **todas** as linhas da versão (as 5 temporadas juntas), com o desvio padrão populacional (o mesmo do `StandardScaler`). Sem isso, a umidade (desvio padrão de 3,98 pontos percentuais na versão completa) pesaria mais de 4 vezes mais que a pressão (0,94 hPa) na distância, só pela unidade de medida (etapa 5, seção 6.2).

Desvios padrão usados (populacionais):

| Versão | Chuva (mm/dia) | Tmáx (°C) | Tmín (°C) | Umidade (p.p.) | Pressão (hPa) |
|---|---|---|---|---|---|
| Completa | 2,83 | 1,28 | 1,29 | 3,98 | 0,94 |
| Mesmas estações | 2,87 | 1,34 | 1,35 | 4,08 | 1,06 |

Os da versão completa são os mesmos da etapa 5, seção 6.2; a etapa 5 não lista os da versão mesmas estações, calculados aqui do mesmo jeito.

### 4.3 A conta

Para cada temporada *c* (neutro, fraco, forte e La Niña):

> D(*c*) = distância euclidiana entre o centroide de 2026/27 e o centroide de *c*, nas 5 anomalias padronizadas.

D é medida em "desvios padrão": D = 1 equivale, por exemplo, a uma diferença de um desvio padrão em uma única anomalia e zero nas outras.

**Relação com o gráfico da PCA.** A PCA com os 5 componentes é só uma rotação dos eixos e preserva as distâncias euclidianas. O gráfico mostra só os 2 primeiros componentes e, por isso, perde parte da distância. A D desta etapa usa as **5 dimensões completas**, sem perda.

## 5. O teste de permutação

### 5.1 A lógica

A pergunta do teste é: **se 2026/27 e a temporada *c* tivessem o mesmo comportamento, uma distância tão grande quanto a observada seria comum?**

- **Hipótese nula:** os rótulos "2026/27" e "*c*" são trocáveis (as duas temporadas vêm da mesma distribuição).
- **Como testar:** trocam-se os rótulos entre as linhas das duas temporadas, muitas vezes, e recalcula-se D a cada troca. Isso mostra como D varia só por acaso.
- **p-valor:** a fração das trocas em que D ficou **maior ou igual** à observada. p pequeno: a distância observada é rara sob a hipótese nula, ou seja, 2026/27 é diferente de *c*.

É a mesma lógica da PERMANOVA de Anderson (2001): uma estatística calculada a partir de distâncias, com o p-valor obtido por permutação, sem supor distribuição normal. Para dados multivariados, o resumo do artigo afirma que "Non-parametric methods, based on permutation tests, are preferable". A estatística aqui é a distância entre os centroides, e não a pseudo-F da PERMANOVA, porque responde diretamente à pergunta do estudo.

### 5.2 Por que as trocas precisam ser restritas

O teste de permutação supõe que, se não houver diferença entre as temporadas, trocar os rótulos das linhas não muda a distribuição dos dados. Isso vale quando as linhas trocadas são **independentes**. Aqui, elas não são:

- **Estações vizinhas no mesmo mês variam juntas** (correlação espacial). Um mês chuvoso no RS é chuvoso em quase todas as estações do RS. Livezey e Chen (1983) mostram que a interdependência em "spatial networks of time-averaged meteorological data" muda a significância de forma "frequently non-trivial".
- **A mesma estação aparece em vários meses e temporadas**, com suas características próprias (altitude, posição).

Se as linhas forem tratadas como independentes, o teste "acha" que há muito mais informação do que há, e o p-valor sai **pequeno demais** (otimista). A solução é trocar os rótulos em **blocos** que preservem a dependência. Segundo Wilks (1997), a correlação espacial "has been handled successfully by resampling methods when the temporal correlation can be neglected"; aplicando a mesma reamostragem a todos os elementos do campo ao mesmo tempo, "the cross correlation between elements of the data vectors is successfully captured by the resampling, rather than through explicit modeling". É o que faz o esquema por mês inteiro: todas as estações de um mês trocam juntas. Anderson (2001) também trata de desenhos com estrutura ("hierarchical (nested)"), em que as permutações respeitam essa estrutura.

### 5.3 Os três esquemas de troca

| Esquema | Versão | O que troca | Nº de trocas | Preserva a correlação espacial? | Papel |
|---|---|---|---|---|---|
| **Mês inteiro** | mesmas estações | Em cada mês, **todas as estações** trocam de rótulo juntas, ou nenhuma | Todas as 2⁶ = 64 combinações (teste **exato**) | **Sim** | **principal** (o mais rigoroso) |
| Estação-mês | mesmas estações | Cada par estação + mês troca (ou não) por conta própria | 9 999 sorteios (Monte Carlo) | Não | complementar (otimista) |
| Dentro do mês | completa | Os rótulos das duas temporadas são embaralhados entre as linhas do mesmo mês (mantendo quantas linhas cada uma tem por mês) | 9 999 sorteios (Monte Carlo) | Não | sensibilidade (otimista) |

**Mês inteiro, em detalhe.** Na versão mesmas estações, cada linha de 2026/27 tem um par exato (mesma estação e mês) na temporada *c*. Trocar o rótulo de um par equivale a inverter o sinal da diferença entre as duas linhas. No esquema por mês inteiro, todos os pares de um mês invertem juntos. Com 6 meses (junho a novembro), há 2⁶ = 64 combinações, e todas são calculadas: o teste é **exato**, sem sorteio.

**Por que a versão completa não usa o mês inteiro.** Nela, 2026/27 e as referências têm **estações diferentes** em cada mês (2026/27 tem 29 estações; neutro, fraco e forte, 56; La Niña, 46). Trocar o mês inteiro trocaria conjuntos de estações diferentes e de tamanhos diferentes, e a hipótese nula de que os dois conjuntos são trocáveis deixaria de fazer sentido. Por isso, a versão completa usa só o embaralhamento dentro do mês, que mantém o mês fixo, mas trata as estações como independentes.

**Como ler os esquemas juntos.** O esquema por mês inteiro é o que respeita a dependência entre estações; os outros dois tratam as estações como independentes e servem para mostrar quanto o resultado depende disso. Se todos apontam na mesma direção, o resultado é robusto; se só os esquemas otimistas dão p pequeno, a diferença pode ser efeito da dependência entre estações.

### 5.4 Como o p-valor é calculado

- **Teste exato (mês inteiro):** p = (nº de combinações com D ≥ observada) / 64. A própria observação é uma das 64 combinações. Como trocar **todos** os meses dá a mesma distância que não trocar nenhum, há só 32 distâncias distintas, e o menor p possível é 2/64 = 1/32 ≈ 0,031.
- **Monte Carlo (os outros dois):** p = (1 + nº de sorteios com D ≥ observada) / (1 + 9 999). Somar 1 no numerador e no denominador conta a própria observação e impede p = 0, como recomendam Phipson e Smyth (2010): p-valores de Monte Carlo calculados sem isso ficam "understated by about 1/m". O menor p possível é 1/10 000 = 0,0001.

### 5.5 Correção para comparações múltiplas (Holm)

A pergunta do estudo tem **3 respostas possíveis**: neutro, fraco ou forte. Testar 3 comparações aumenta a chance de achar uma diferença "significativa" por acaso. Por isso, os p-valores das 3 respostas são corrigidos pelo procedimento de Holm (1979), que controla essa chance "for any combination of true hypotheses": o menor p é multiplicado por 3, o segundo por 2 e o terceiro por 1, mantendo a ordem (coluna `p_holm`).

A **La Niña** fica fora da correção: ela é contraste, não resposta (etapa 1, seção 6.6). Seu p-valor é mostrado sem ajuste.

### 5.6 O limite do teste com 6 meses (importante)

Com só 6 meses de 2026/27, o teste por mês inteiro **tem pouca resolução**:

| Meses de 2026/27 | Combinações | Menor p possível | Menor p após Holm (3 comparações) |
|---|---|---|---|
| 6 (jun–nov, hoje) | 64 | 1/32 ≈ 0,031 | 3/32 ≈ 0,094 |
| 7 (até dez) | 128 | 1/64 ≈ 0,016 | 3/64 ≈ 0,047 |
| 9 (até fev) | 512 | 1/256 ≈ 0,004 | 3/256 ≈ 0,012 |
| 12 (jun–mai, completo) | 4 096 | 1/2 048 ≈ 0,0005 | 3/2 048 ≈ 0,0015 |

Ou seja: **hoje, o teste por mês inteiro não consegue chegar a p < 0,05 depois da correção de Holm, qualquer que seja o resultado**. Isso não é defeito do script; é o tamanho real da informação: são 6 "campos" mensais por temporada, e é com esse número que o teste trabalha quando respeita a correlação entre as estações. A cada mês novo, o número de combinações dobra. Esse limite precisa ser declarado em qualquer uso do resultado.

## 6. Intervalo de confiança: bootstrap por estação

O bootstrap (Efron e Tibshirani, 1993) estima a incerteza de um número sorteando os dados **com reposição** muitas vezes e recalculando o número a cada sorteio. O intervalo de 95 % vai do percentil 2,5 ao 97,5 dos valores obtidos.

**O que se sorteia: estações.** Em cada reamostra, sorteiam-se tantas estações quantas há na versão (56 na completa, 24 na mesmas estações), com reposição, e **cada estação sorteada leva todas as suas linhas** (todos os meses e todas as temporadas). Isso mantém juntas as linhas da mesma estação. É uma **escolha deste estudo**: responde à pergunta "o resultado depende de quais estações entraram na amostra?".

**Detalhes:**

- A padronização fica **fixa** (a da seção 4.2) em todas as reamostras, para medir só o efeito da escolha das estações.
- 9 999 reamostras, semente fixa. Uma reamostra sem nenhuma linha de alguma temporada seria descartada (o relatório informa quantas; hoje, nenhuma).
- O bootstrap trata as **estações como independentes entre si**. Como estações vizinhas são correlacionadas (seção 5.2), os intervalos tendem a ser **estreitos demais** (otimistas).

**O que o bootstrap produz** (para cada versão):

| Saída | O que é |
|---|---|
| Intervalo de 95 % de cada D(*c*) | Faixa da distância de 2026/27 a cada temporada |
| Frequência em que cada resposta é a mais próxima | % das reamostras em que neutro, fraco ou forte foi o centroide mais próximo do de 2026/27 (só entre as 3 respostas) |
| Intervalo de 95 % de D(A) − D(B) | Para cada par de temporadas: se o intervalo fica todo abaixo de zero, 2026/27 está mais perto de A em praticamente todas as reamostras |
| Frequência em que A fica mais perto que B | % das reamostras com D(A) < D(B) |

As frequências **não são probabilidades** de 2026/27 "ser" de uma classe; dizem só quão estável é a ordem das distâncias quando as estações mudam.

## 7. Quanto cada variável pesa na distância

Para cada temporada *c*, o script mostra a diferença entre os centroides em **cada anomalia** (2026/27 − *c*):

- em **unidades originais** (mm/dia, °C, pontos percentuais, hPa), para leitura física;
- **padronizada** (em desvios padrão);
- como **parcela da distância ao quadrado** (%): D² é a soma dos quadrados das 5 diferenças padronizadas, e a parcela diz quanto de D² vem de cada variável.

Isso mostra **quais variáveis** fazem 2026/27 ficar perto ou longe de cada temporada.

## 8. Resultado (dados até 30/11/2026)

Números completos, com todos os esquemas e pares, em `dados_processados/distancia_centroides/relatorio_distancias.md`. Aqui, só o resumo, **sem interpretação**.

### 8.1 Distância de 2026/27 a cada temporada

| Temporada | Completa: D (IC 95 %) | Mesmas estações: D (IC 95 %) | Mesmas estações: mais próxima entre as respostas (% das reamostras) |
|---|---|---|---|
| neutro (2013/14) | 1,422 (1,184 a 1,805) | 1,326 (1,113 a 1,739) | 0,0 |
| fraco (2018/19) | 0,752 (0,542 a 1,184) | 0,640 (0,459 a 1,136) | 92,4 |
| forte (2015/16) | 1,209 (0,889 a 1,606) | 1,127 (0,772 a 1,546) | 7,6 |
| La Niña (2010/11) | 1,911 (1,629 a 2,304) | 2,045 (1,711 a 2,561) | — |

### 8.2 Testes de permutação

| Temporada | Mesmas estações, mês inteiro: p (Holm) | Mesmas estações, estação-mês: p (Holm) | Completa, dentro do mês: p (Holm) |
|---|---|---|---|
| neutro (2013/14) | 0,156 (0,469) | 0,0001 (0,0003) | 0,0001 (0,0003) |
| fraco (2018/19) | 0,719 (1,000) | 0,083 (0,083) | 0,0001 (0,0003) |
| forte (2015/16) | 0,531 (1,000) | 0,0008 (0,0016) | 0,0001 (0,0003) |
| La Niña (2010/11) | 0,094 (sem ajuste) | 0,0001 (sem ajuste) | 0,0001 (sem ajuste) |

No teste por mês inteiro, o menor p possível hoje é 0,031 (0,094 após Holm; seção 5.6). Os p-valores de Monte Carlo (as duas últimas colunas) têm erro de sorteio: o 0,0008 do forte, por exemplo, fica em cerca de 0,0020 com 2 milhões de sorteios (seção 9, item 7).

## 9. Limitações

1. **Só 6 meses de 2026/27** (junho a novembro). O teste que respeita a correlação entre estações tem resolução limitada (seção 5.6), e a temporada ainda está em andamento.
2. **Correlação entre meses.** O teste por mês inteiro inverte (ou não) cada mês por conta própria, ou seja, supõe que as diferenças dos 6 meses sejam independentes entre si. Meses vizinhos são correlacionados, e isso também pode deixar o p-valor pequeno demais. Wilks (1997) trata a correlação temporal com o bootstrap de "moving blocks", o que não é viável com só 6 meses.
3. **Esquemas otimistas.** O teste por estação-mês, o teste dentro do mês e o bootstrap por estação tratam as estações como independentes; seus p-valores e intervalos tendem a ser pequenos e estreitos demais (seção 5.2).
4. **Composição da rede** na versão completa: as temporadas têm estações diferentes, e parte da distância pode vir disso (etapa 5, seção 5.1). Por isso, a versão principal é a mesmas estações.
5. **Mesmo peso para as 5 anomalias.** A padronização dá o mesmo peso a cada variável (seção 4.2). Uma variável com diferença grande entre temporadas pode dominar a distância (seção 7). A tabela por variável existe para tornar isso visível.
6. **Herdadas das etapas anteriores:** a normal tem só 3 temporadas (etapa 4, seção 6), 2026/27 tem mais linhas no RS (etapa 5, seção 5.1) e os casos suspeitos registrados nas etapas 3 e 4 (por exemplo, a umidade de Santo Augusto, A805, com 1 linha de 2026/27 em cada versão; etapa 4, seção 12).
7. **Reprodutibilidade dos sorteios.** O resultado é o mesmo a cada rodada (semente fixa), com o numpy de `requirements.txt` (2.3.2). Com outra semente ou outra versão do numpy, os sorteios mudam e, com eles, os p-valores de Monte Carlo e os intervalos; o teste exato e as distâncias não dependem de sorteio. Com 9 999 sorteios, a variação dos p-valores pequenos pode ser grande **em proporção**: o p do forte no teste por estação-mês saiu 0,0008, mas, estimado com 2 milhões de sorteios (conferência da revisão de 05/12/2026), fica em cerca de 0,0020 (Holm cerca de 0,004). O do fraco (0,083) e o do neutro (0,0001) ficaram próximos do estimado com 2 milhões (cerca de 0,080 e de 0,00001). Nenhuma conclusão em relação a 0,05 muda.

## 10. Conferências feitas (05/12/2026)

| O que foi conferido | Resultado |
|---|---|
| Seleção igual à da etapa 5 | O script confere, a cada rodada, que as linhas são idênticas às dos arquivos `entrada_reduzlab*.csv` |
| Distâncias | Recalculadas de forma independente (pandas, agrupando por classe): iguais até a 5ª casa decimal |
| Teste exato por mês inteiro | Refeito trocando os rótulos de verdade e recalculando os centroides nas 64 combinações (sem o atalho da inversão de sinal): mesmos p-valores |
| Correção de Holm | Refeita à mão: mesmos valores |
| Bootstrap | 300 reamostras refeitas concatenando as linhas das estações sorteadas (sem o atalho vetorizado): maior diferença de 10⁻¹⁵ |
| Desvios padrão da padronização | Iguais aos da etapa 5, seção 6.2 |
| Reprodutibilidade | Duas rodadas seguidas: os 5 arquivos de saída idênticos byte a byte |

## 11. Arquivos gerados em `dados_processados/distancia_centroides/`

| Arquivo | Conteúdo (uma linha por...) | Colunas principais |
|---|---|---|
| `distancias.csv` | versão × temporada | `distancia`, `ic95_inferior`, `ic95_superior`, `freq_mais_proxima_pct`, `linhas_2026`, `linhas_referencia`, `papel` (resposta ou contraste) |
| `testes_permutacao.csv` | versão × temporada × esquema | `esquema`, `exato`, `n_permutacoes`, `p_minimo_possivel`, `p`, `p_holm` (vazio para a La Niña) |
| `diferencas_entre_referencias.csv` | versão × par de temporadas (A, B) | `distancia_a_menos_b` (negativa: 2026/27 mais perto de A), `ic95_inferior`, `ic95_superior`, `freq_a_mais_perto_pct` |
| `diferencas_por_variavel.csv` | versão × temporada × anomalia | `media_2026`, `media_referencia`, `diferenca` (unidade original), `diferenca_padronizada`, `parcela_distancia_pct` |
| `relatorio_distancias.md` | — | Todas as tabelas acima em formato legível |

Os números dos CSVs têm 5 casas decimais. Nomes das versões: `completa` e `mesmas_estacoes`. Nomes dos esquemas: `mes_inteiro`, `estacao_mes` e `dentro_do_mes`.

## 12. Como reproduzir

Depois das etapas 3 a 5 (README, "Como reproduzir"):

```bash
python scripts/distancia_centroides.py
python scripts/graficos_distancia.py
```

O primeiro leva cerca de 2 segundos; o segundo, cerca de 10. Resumo esperado na tela (dados até 30/11/2026):

```
completa: 819 linhas | distância de 2026/27: neutro 1.422 | fraco 0.752 | forte 1.209 | la nina 1.911
mesmas_estacoes: 280 linhas | distância de 2026/27: neutro 1.326 | fraco 0.640 | forte 1.127 | la nina 2.045
```

Parâmetros no início do script: `N_PERMUTACOES = 9999`, `N_BOOTSTRAP = 9999`, `SEMENTE = 42`, `NIVEL = 0.95`. Quando o INMET publicar novos meses, basta rodar as etapas 3 a 6 de novo: os meses entram sozinhos, e o teste por mês inteiro passa a ter 2^(nº de meses) combinações.

## 13. Gráficos

O script `scripts/graficos_distancia.py` desenha os números desta etapa. Ele **não calcula nada novo**: importa o `distancia_centroides.py` e usa a mesma seleção, a mesma padronização e os mesmos sorteios (mesma semente). Cada gráfico é gravado em `graficos/distancia_centroides/` em **PNG** (para ver) e em **PDF** (para o artigo).

| Arquivo | O que mostra | Como ler |
|---|---|---|
| `1_centroides_pca` | Em cima: todos os pontos no plano da PCA (2026/27 em azul, as demais temporadas em cinza) e os centroides. Embaixo: ampliação só dos centroides, com linhas tracejadas de 2026/27 até cada um; a legenda dá D e a distância no plano | Liga esta etapa aos gráficos do ReduzLab. Os 2 eixos têm a mesma escala, para as distâncias não ficarem distorcidas. A distância "no plano" é sempre menor ou igual a D, porque os outros 3 componentes ficam de fora; o canto do gráfico informa quanto da variância os 2 componentes explicam |
| `2_distancias` | D de 2026/27 a cada temporada, com o intervalo de 95 % do bootstrap, nas duas versões | Menor D: mais parecido. Intervalos que se sobrepõem: a ordem entre essas temporadas não é estável quando as estações mudam |
| `3_distribuicao_acaso` | Para cada esquema de troca (linhas) e cada temporada (colunas): as distâncias obtidas trocando os rótulos (barras) e a distância observada (linha preta), com o p-valor | Linha no meio das barras: distância comum sob o acaso (p alto). Linha à direita de todas as barras: distância rara (p baixo). Na primeira linha (mês inteiro) há só 64 trocas, com 32 distâncias distintas (seção 5.6) |
| `4_diferencas_por_variavel` | Diferença entre os centroides (2026/27 − temporada) em cada anomalia, nas duas versões | Barras em desvios padrão (a escala de D); números na unidade original. Mostra quais variáveis fazem 2026/27 ficar perto ou longe de cada temporada (seção 7) |

**A PCA do gráfico 1** é calculada com o numpy (decomposição em valores singulares das anomalias padronizadas), com a convenção de sinal do scikit-learn: em cada componente, o maior peso em valor absoluto fica positivo. Conferido em 05/12/2026: as coordenadas da versão completa coincidem com as de `graficos/PCA.html`, gerado pelo ReduzLab, inclusive no sinal (maior diferença da ordem de 10⁻¹⁴). Cada versão tem a sua própria PCA, como teria no ReduzLab.

**Cores e legibilidade.** Azul e laranja (as duas primeiras cores da paleta de referência usada na preparação, validadas para daltonismo) separam 2026/27 das demais temporadas (gráfico 1) e a versão completa da mesmas estações (gráficos 2 e 4). A identidade nunca depende só da cor: as temporadas têm marcadores de formas diferentes, e as versões têm legenda e formas próprias (círculo e quadrado). Os números usam vírgula decimal.

**Reprodutibilidade.** Os PNG e os PDF são gravados sem data, e duas rodadas seguidas dão arquivos idênticos byte a byte (com o matplotlib de `requirements.txt`, 3.11.2). Com outra versão do matplotlib, a aparência pode mudar um pouco, mas os números desenhados não.

## 14. Referências

Cada uma tem uma pasta em `docs/referencias/`, com o `FONTE.md` (endereço, data da consulta, o que foi lido e os trechos usados). Nenhuma tem o PDF; de todas, só o resumo ou os dados bibliográficos foram lidos.

- ANDERSON, M. J. A new method for non-parametric multivariate analysis of variance. *Austral Ecology*, v. 26, n. 1, p. 32–46, 2001. DOI: 10.1111/j.1442-9993.2001.01070.pp.x. Seções 5.1 e 5.2.
- EFRON, B.; TIBSHIRANI, R. J. *An Introduction to the Bootstrap*. New York: Chapman & Hall, 1993. Seção 6. (O DOI 10.1201/9780429246593 é o da reimpressão da Chapman and Hall/CRC, 1994.) **Só os dados bibliográficos foram conferidos.**
- HOLM, S. A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, v. 6, p. 65–70, 1979. Seção 5.5.
- LIVEZEY, R. E.; CHEN, W. Y. Statistical Field Significance and its Determination by Monte Carlo Techniques. *Monthly Weather Review*, v. 111, n. 1, p. 46–59, 1983. DOI: 10.1175/1520-0493(1983)111<0046:SFSAID>2.0.CO;2. Seção 5.2.
- PHIPSON, B.; SMYTH, G. K. Permutation P-values Should Never Be Zero: Calculating Exact P-values When Permutations Are Randomly Drawn. *Statistical Applications in Genetics and Molecular Biology*, v. 9, n. 1, artigo 39, 2010. DOI: 10.2202/1544-6115.1585. Seção 5.4.
- WILKS, D. S. Resampling Hypothesis Tests for Autocorrelated Fields. *Journal of Climate*, v. 10, n. 1, p. 65–82, 1997. DOI: 10.1175/1520-0442(1997)010<0065:RHTFAF>2.0.CO;2. Seções 5.2 e 9.

**Escolhas deste estudo** (não atribuídas a nenhuma referência): a distância entre centroides como estatística; os três esquemas de troca e qual é o principal; o bootstrap por estação com a padronização fixa; aplicar Holm só às 3 respostas possíveis; a semente e o número de sorteios.
