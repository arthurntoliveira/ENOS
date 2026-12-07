"""Distância entre centroides (etapa 6): de qual temporada de referência 2026/27 está mais perto?

Documentação completa: docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md

Ideia:
  Cada temporada é uma nuvem de pontos (um ponto = uma estação-mês, com as 5 anomalias). O
  "centro" da nuvem (centroide) é a média das 5 anomalias padronizadas. O script mede a distância
  entre o centro de 2026/27 e o centro de cada temporada de referência e verifica, com testes de
  permutação, se essa distância é maior do que o acaso produziria.

O que faz, para cada uma das duas versões da etapa 5 (completa e mesmas estações):
  1. Refaz a seleção da etapa 5 (mesma função) e confere que ela bate com os arquivos do ReduzLab.
  2. Padroniza as 5 anomalias como o ReduzLab (média 0 e desvio padrão 1 em cada coluna, com o
     desvio padrão populacional, igual ao StandardScaler).
  3. Calcula a distância euclidiana entre o centroide de 2026/27 e o de cada outra temporada.
  4. Testes de permutação (H0: 2026/27 e a temporada comparada vêm da mesma distribuição):
       - mesmas estações, troca do MÊS INTEIRO (todas as estações juntas): exato, 2^(nº de meses)
         combinações; preserva a correlação espacial entre as estações.
       - mesmas estações, troca por ESTAÇÃO-MÊS: Monte Carlo; ignora a correlação espacial.
       - completa, embaralhamento DENTRO DE CADA MÊS: Monte Carlo; ignora a correlação espacial.
     Correção de Holm nas 3 comparações que são respostas possíveis (neutro, fraco e forte).
  5. Bootstrap por estação: intervalo de 95 % de cada distância, da diferença entre duas
     distâncias e frequência com que cada temporada fica mais perto.
  6. Diferença entre os centroides em cada variável (quanto cada uma pesa na distância).
  7. Sensibilidade: distâncias sem cada mês, sem a umidade e sem a estação de umidade suspeita, e
     bootstrap por mês (exato enquanto couber na memória), para ver se a ordem depende de poucos dados.

Uso:
    python scripts/distancia_centroides.py

Lê    <ENOS>/dados_processados/montagem_base/base_analise.csv (pela seleção da etapa 5)
      <ENOS>/dados_processados/limpeza_reduzlab/*.csv          (só para conferência)
Grava em <ENOS>/dados_processados/distancia_centroides:
    distancias.csv                       distância de 2026/27 a cada temporada, com o intervalo
    testes_permutacao.csv                p-valores de cada esquema de permutação
    diferencas_entre_referencias.csv     "2026/27 está mais perto de A do que de B?"
    diferencas_por_variavel.csv          diferença entre os centroides em cada anomalia
    sensibilidade.csv                    distâncias em cada cenário de sensibilidade e bootstrap por mês
    relatorio_distancias.md              resumo legível de tudo isso

O resultado é sempre o mesmo: os sorteios usam semente fixa (SEMENTE).
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# A seleção das linhas é a da etapa 5: importada, e não copiada, para as duas etapas nunca divergirem.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from limpeza_reduzlab import ENOS, ROTULO, VARIAVEIS, selecionar  # noqa: E402
from limpeza_reduzlab import ENTRADA as BASE_ANALISE  # noqa: E402
from limpeza_reduzlab import SAIDA as PASTA_REDUZLAB  # noqa: E402

SAIDA = ENOS / "dados_processados" / "distancia_centroides"

EM_ESTUDO = "em estudo"
RESPOSTAS = ["neutro", "fraco", "forte"]  # as respostas possíveis da pergunta do estudo
CONTRASTE = "la nina"  # fase oposta: serve de contraste, não é resposta (etapa 1, seção 6.6)
REFERENCIAS = RESPOSTAS + [CONTRASTE]

N_PERMUTACOES = 999_999  # sorteios dos testes de Monte Carlo (p estável na 3ª casa; menor p = 1e-6)
BLOCO = 50_000  # sorteios por bloco (limita a memória)
N_BOOTSTRAP = 9999  # reamostras do bootstrap
LIMITE_EXATO_MESES = 1_000_000  # bootstrap por mês: exato se M^M <= isto (até 7 meses); acima, sorteio
SEMENTE = 42  # semente fixa (a mesma usada pelo ReduzLab na amostragem)
NIVEL = 0.95  # nível dos intervalos do bootstrap

VERSOES = {  # nome curto -> arquivo da etapa 5
    "completa": "entrada_reduzlab.csv",
    "mesmas_estacoes": "entrada_reduzlab_mesmas_estacoes.csv",
}


# --------------------------------------------------------------------------------------------
# Preparação
# --------------------------------------------------------------------------------------------
def carregar():
    """Devolve as duas versões (com estação e mês) e confere que batem com os arquivos da etapa 5."""
    base = pd.read_csv(BASE_ANALISE)
    selecao = selecionar(base)
    versoes = {}
    for curto, arquivo in VERSOES.items():
        df = selecao[arquivo].reset_index(drop=True)
        gravado = pd.read_csv(PASTA_REDUZLAB / arquivo)
        # Mesmas linhas, na mesma ordem, com os mesmos valores do arquivo que vai para o ReduzLab.
        pd.testing.assert_frame_equal(df[[ROTULO] + VARIAVEIS], gravado)
        assert set(df[ROTULO]) == set(REFERENCIAS + [EM_ESTUDO]), f"{curto}: classes inesperadas"
        versoes[curto] = df
    return versoes


def padronizar(df):
    """Média 0 e desvio padrão 1 em cada anomalia (desvio populacional, como o StandardScaler)."""
    valores = df[VARIAVEIS].to_numpy(dtype=float)
    media = valores.mean(axis=0)
    desvio = valores.std(axis=0, ddof=0)
    return (valores - media) / desvio, media, desvio


def distancia(x_a, x_b):
    """Distância euclidiana entre os centroides (médias) de dois conjuntos de pontos."""
    return float(np.linalg.norm(x_a.mean(axis=0) - x_b.mean(axis=0)))


def holm(p_valores):
    """Correção de Holm (1979) para comparações múltiplas. Devolve os p-valores ajustados."""
    p = np.asarray(p_valores, dtype=float)
    ordem = np.argsort(p, kind="stable")
    k = len(p)
    ajustado = np.empty(k)
    maximo = 0.0
    for posicao, indice in enumerate(ordem):
        maximo = max(maximo, min(1.0, (k - posicao) * p[indice]))
        ajustado[indice] = maximo
    return ajustado


# --------------------------------------------------------------------------------------------
# Testes de permutação
# --------------------------------------------------------------------------------------------
def pares_alinhados(df, x, referencia):
    """Na versão mesmas estações: linhas de 2026/27 e da referência, alinhadas por estação + mês."""
    chave = ["codigo", "mes"]
    a = df[df[ROTULO] == EM_ESTUDO].sort_values(chave)
    b = df[df[ROTULO] == referencia].sort_values(chave)
    assert (a[chave].to_numpy() == b[chave].to_numpy()).all(), "estação + mês desalinhados"
    return x[a.index] - x[b.index], a["mes"].to_numpy()


def teste_mes_inteiro(delta, meses):
    """Troca exata por mês inteiro: em cada mês, ou todas as estações trocam de rótulo, ou nenhuma.

    Com as linhas alinhadas, trocar o rótulo de um par só inverte o sinal da diferença dele. Todas
    as 2^M combinações são avaliadas (teste exato); p = fração das combinações com distância maior
    ou igual à observada (a própria observação é uma delas).
    """
    lista_meses = np.unique(meses)
    posicao = np.searchsorted(lista_meses, meses)
    sinais = np.array(list(itertools.product([1.0, -1.0], repeat=len(lista_meses))))
    d = np.linalg.norm(sinais[:, posicao] @ delta / len(delta), axis=1)
    d_obs = float(np.linalg.norm(delta.mean(axis=0)))
    p = float(np.mean(d >= d_obs * (1 - 1e-12)))
    # Trocar todos os meses dá a mesma distância que não trocar nenhum: só metade são distintas.
    p_minimo = 2 / len(sinais)
    return p, len(sinais), p_minimo, d


def teste_estacao_mes(delta, rng):
    """Troca por estação-mês: cada par troca de rótulo (ou não) por conta própria. Monte Carlo."""
    partes = []
    for inicio in range(0, N_PERMUTACOES, BLOCO):
        sinais = rng.choice([1.0, -1.0], size=(min(BLOCO, N_PERMUTACOES - inicio), len(delta)))
        partes.append(np.linalg.norm(sinais @ delta / len(delta), axis=1))
    d = np.concatenate(partes)
    d_obs = float(np.linalg.norm(delta.mean(axis=0)))
    # p-valor de Monte Carlo com a observação incluída (Phipson e Smyth, 2010).
    p = (1 + int(np.sum(d >= d_obs * (1 - 1e-12)))) / (N_PERMUTACOES + 1)
    return p, N_PERMUTACOES, 1 / (N_PERMUTACOES + 1), d


def teste_dentro_do_mes(df, x, referencia, rng):
    """Versão completa: embaralha os rótulos de 2026/27 e da referência dentro de cada mês.

    Mantém quantas linhas de cada rótulo há em cada mês. Monte Carlo.
    """
    par = df[df[ROTULO].isin([EM_ESTUDO, referencia])]
    x_par = x[par.index]
    rotulo = (par[ROTULO] == EM_ESTUDO).to_numpy()
    meses = par["mes"].to_numpy()
    d_obs = distancia(x_par[rotulo], x_par[~rotulo])

    n_estudo = rotulo.sum()
    partes = []
    for inicio in range(0, N_PERMUTACOES, BLOCO):
        n = min(BLOCO, N_PERMUTACOES - inicio)
        sorteados = np.empty((n, len(par)), dtype=bool)
        for mes in np.unique(meses):
            colunas = np.flatnonzero(meses == mes)
            ordem = rng.random((n, len(colunas))).argsort(axis=1)
            sorteados[:, colunas] = rotulo[colunas][ordem]
        centro_estudo = sorteados @ x_par / n_estudo
        centro_ref = (~sorteados) @ x_par / (len(par) - n_estudo)
        partes.append(np.linalg.norm(centro_estudo - centro_ref, axis=1))
    d = np.concatenate(partes)
    p = (1 + int(np.sum(d >= d_obs * (1 - 1e-12)))) / (N_PERMUTACOES + 1)
    return p, N_PERMUTACOES, 1 / (N_PERMUTACOES + 1), d


# --------------------------------------------------------------------------------------------
# Bootstrap por estação
# --------------------------------------------------------------------------------------------
def bootstrap_estacoes(df, x, rng):
    """Sorteia estações com reposição (cada uma leva todas as suas linhas) e recalcula as distâncias.

    Devolve uma tabela N x 4 (distância de 2026/27 a cada referência) e o número de reamostras
    descartadas por ficarem sem nenhuma linha de alguma temporada.
    """
    classes = [EM_ESTUDO] + REFERENCIAS
    estacoes = np.unique(df["codigo"])
    i_estacao = np.searchsorted(estacoes, df["codigo"].to_numpy())
    i_classe = np.array([classes.index(c) for c in df[ROTULO]])

    soma = np.zeros((len(estacoes), len(classes), len(VARIAVEIS)))
    contagem = np.zeros((len(estacoes), len(classes)))
    np.add.at(soma, (i_estacao, i_classe), x)
    np.add.at(contagem, (i_estacao, i_classe), 1)

    pesos = rng.multinomial(len(estacoes), np.full(len(estacoes), 1 / len(estacoes)), size=N_BOOTSTRAP)
    n_linhas = pesos @ contagem  # N x classes
    validas = (n_linhas > 0).all(axis=1)
    centros = np.einsum("ne,ecv->ncv", pesos[validas], soma) / n_linhas[validas][:, :, None]
    distancias = np.linalg.norm(centros[:, 1:, :] - centros[:, :1, :], axis=2)  # N x referências
    return distancias, int((~validas).sum())


def intervalo(valores):
    cauda = (1 - NIVEL) / 2 * 100
    return np.percentile(valores, [cauda, 100 - cauda])


# --------------------------------------------------------------------------------------------
# Sensibilidade: a ordem das distâncias depende de um mês, de uma variável ou de uma estação?
# --------------------------------------------------------------------------------------------
UMIDADE = "anom_ur_pct"
ESTACAO_SUSPEITA = "A805"  # Santo Augusto: umidade não homogênea (etapa 4, casos suspeitos)


def distancias_de(x, rotulos):
    """Distância do centroide de 2026/27 ao de cada referência."""
    centro = x[rotulos == EM_ESTUDO].mean(axis=0)
    return {ref: float(np.linalg.norm(centro - x[rotulos == ref].mean(axis=0))) for ref in REFERENCIAS}


def bootstrap_meses(df, x, rng):
    """Reamostra os meses com reposição; cada mês sorteado leva todas as suas linhas, de todas as
    temporadas. Com M meses há M^M sequências igualmente prováveis: se couberem na memória
    (M^M <= LIMITE_EXATO_MESES, até 7 meses), todas são avaliadas (exato); acima disso, sorteiam-se
    N_BOOTSTRAP sequências com semente fixa.

    Mede a incerteza que vem de ter só M campos mensais, a unidade que o teste por mês inteiro
    também usa. Devolve a tabela (sequências x referências), as sequências descartadas e se foi exato.
    """
    classes = [EM_ESTUDO] + REFERENCIAS
    meses = np.unique(df["mes"])
    i_mes = np.searchsorted(meses, df["mes"].to_numpy())
    i_classe = np.array([classes.index(c) for c in df[ROTULO]])
    soma = np.zeros((len(meses), len(classes), x.shape[1]))
    contagem = np.zeros((len(meses), len(classes)))
    np.add.at(soma, (i_mes, i_classe), x)
    np.add.at(contagem, (i_mes, i_classe), 1)

    exato = len(meses) ** len(meses) <= LIMITE_EXATO_MESES
    if exato:
        sequencias = np.array(list(itertools.product(range(len(meses)), repeat=len(meses))))
    else:
        sequencias = rng.integers(0, len(meses), size=(N_BOOTSTRAP, len(meses)))
    pesos = np.zeros((len(sequencias), len(meses)))
    np.add.at(pesos, (np.arange(len(sequencias))[:, None], sequencias), 1)
    n_linhas = pesos @ contagem
    validas = (n_linhas > 0).all(axis=1)
    centros = np.einsum("nm,mcv->ncv", pesos[validas], soma) / n_linhas[validas][:, :, None]
    return np.linalg.norm(centros[:, 1:, :] - centros[:, :1, :], axis=2), int((~validas).sum()), exato


def sensibilidade(curto, df):
    """Recalcula as distâncias retirando um mês por vez, a umidade ou a estação suspeita, e faz o
    bootstrap por mês. A padronização é sempre a da versão inteira (como no bootstrap por estação),
    para medir só o efeito das linhas ou da variável retiradas."""
    x, _, _ = padronizar(df)
    rotulos = df[ROTULO].to_numpy()
    cenarios = [("todas as linhas", np.ones(len(df), bool), slice(None))]
    for mes in sorted(df["mes"].unique()):
        cenarios.append((f"sem o mês {mes}", (df["mes"] != mes).to_numpy(), slice(None)))
    sem_ur = [k for k, v in enumerate(VARIAVEIS) if v != UMIDADE]
    cenarios.append(("sem a umidade", np.ones(len(df), bool), sem_ur))
    if (df["codigo"] == ESTACAO_SUSPEITA).any():
        cenarios.append((f"sem a estação {ESTACAO_SUSPEITA}", (df["codigo"] != ESTACAO_SUSPEITA).to_numpy(), slice(None)))

    linhas = []
    for nome, linhas_usadas, colunas in cenarios:
        d = distancias_de(x[linhas_usadas][:, colunas], rotulos[linhas_usadas])
        perto = min(RESPOSTAS, key=d.get)
        for ref in REFERENCIAS:
            linhas.append({"versao": curto, "cenario": nome, "referencia": ref, "distancia": d[ref],
                           "mais_proxima": perto, "ic95_inferior": np.nan, "ic95_superior": np.nan,
                           "freq_mais_proxima_pct": np.nan})

    boot, descartadas, exato = bootstrap_meses(df, x, np.random.default_rng([SEMENTE, 100]))
    nome_boot = "bootstrap por mês (exato)" if exato else "bootstrap por mês (sorteio)"
    mais_perto = np.argmin(boot[:, : len(RESPOSTAS)], axis=1)
    d = distancias_de(x, rotulos)
    for j, ref in enumerate(REFERENCIAS):
        inf, sup = intervalo(boot[:, j])
        linhas.append({"versao": curto, "cenario": nome_boot, "referencia": ref,
                       "distancia": d[ref], "mais_proxima": min(RESPOSTAS, key=d.get),
                       "ic95_inferior": inf, "ic95_superior": sup,
                       "freq_mais_proxima_pct": (100 * np.mean(mais_perto == j)) if ref in RESPOSTAS else np.nan})
    return pd.DataFrame(linhas), {"sequencias": len(boot) + descartadas, "descartadas": descartadas,
                                  "metodo": "exato" if exato else f"sorteio, semente {SEMENTE}"}


# --------------------------------------------------------------------------------------------
# Análise de uma versão
# --------------------------------------------------------------------------------------------
def analisar(curto, df, semente):
    x, media, desvio = padronizar(df)
    estudo = (df[ROTULO] == EM_ESTUDO).to_numpy()
    sementes = np.random.SeedSequence([SEMENTE, semente]).spawn(len(REFERENCIAS) + 1)

    # Distâncias observadas e bootstrap.
    boot, descartadas = bootstrap_estacoes(df, x, np.random.default_rng(sementes[-1]))
    mais_perto = np.argmin(boot[:, : len(RESPOSTAS)], axis=1)  # só entre as respostas possíveis

    linhas_dist, linhas_teste, linhas_var = [], [], []
    nulas = {}  # (referência, esquema) -> distâncias de cada troca (usadas pelos gráficos)
    for j, ref in enumerate(REFERENCIAS):
        e_ref = (df[ROTULO] == ref).to_numpy()
        d = distancia(x[estudo], x[e_ref])
        inf, sup = intervalo(boot[:, j])
        linhas_dist.append({
            "versao": curto,
            "referencia": ref,
            "papel": "resposta" if ref in RESPOSTAS else "contraste",
            "linhas_2026": int(estudo.sum()),
            "linhas_referencia": int(e_ref.sum()),
            "distancia": d,
            "ic95_inferior": inf,
            "ic95_superior": sup,
            "freq_mais_proxima_pct": (100 * np.mean(mais_perto == j)) if ref in RESPOSTAS else np.nan,
        })

        # Testes de permutação.
        rng = np.random.default_rng(sementes[j])
        if curto == "mesmas_estacoes":
            delta, meses = pares_alinhados(df, x, ref)
            esquemas = {
                "mes_inteiro": teste_mes_inteiro(delta, meses),
                "estacao_mes": teste_estacao_mes(delta, rng),
            }
        else:
            esquemas = {"dentro_do_mes": teste_dentro_do_mes(df, x, ref, rng)}
        for esquema, (p, n, p_min, d_nula) in esquemas.items():
            nulas[(ref, esquema)] = d_nula
            linhas_teste.append({
                "versao": curto,
                "referencia": ref,
                "papel": "resposta" if ref in RESPOSTAS else "contraste",
                "esquema": esquema,
                "exato": esquema == "mes_inteiro",
                "n_permutacoes": n,
                "p_minimo_possivel": p_min,
                "p": p,
            })

        # Diferença entre os centroides em cada variável.
        dif_pad = x[estudo].mean(axis=0) - x[e_ref].mean(axis=0)
        for k, var in enumerate(VARIAVEIS):
            m_estudo = df.loc[estudo, var].mean()
            m_ref = df.loc[e_ref, var].mean()
            linhas_var.append({
                "versao": curto,
                "referencia": ref,
                "variavel": var,
                "media_2026": m_estudo,
                "media_referencia": m_ref,
                "diferenca": m_estudo - m_ref,
                "diferenca_padronizada": dif_pad[k],
                "parcela_distancia_pct": 100 * dif_pad[k] ** 2 / np.sum(dif_pad**2),
            })

    # Holm só nas respostas possíveis, dentro de cada esquema.
    testes = pd.DataFrame(linhas_teste)
    testes["p_holm"] = np.nan
    for esquema in testes["esquema"].unique():
        sel = (testes["esquema"] == esquema) & (testes["papel"] == "resposta")
        testes.loc[sel, "p_holm"] = holm(testes.loc[sel, "p"])

    # "2026/27 está mais perto de A do que de B?" para cada par de referências.
    linhas_par = []
    for (ia, a), (ib, b) in itertools.combinations(enumerate(REFERENCIAS), 2):
        dif = boot[:, ia] - boot[:, ib]
        inf, sup = intervalo(dif)
        d_a = linhas_dist[ia]["distancia"]
        d_b = linhas_dist[ib]["distancia"]
        linhas_par.append({
            "versao": curto,
            "referencia_a": a,
            "referencia_b": b,
            "distancia_a_menos_b": d_a - d_b,
            "ic95_inferior": inf,
            "ic95_superior": sup,
            "freq_a_mais_perto_pct": 100 * np.mean(dif < 0),
        })

    info = {
        "linhas": len(df),
        "estacoes": df["codigo"].nunique(),
        "meses": sorted(df["mes"].unique().tolist()),
        "media": media,
        "desvio": desvio,
        "descartadas": descartadas,
        "x": x,  # anomalias padronizadas (para os gráficos)
        "nulas": nulas,
        "bootstrap": boot,
    }
    return pd.DataFrame(linhas_dist), testes, pd.DataFrame(linhas_par), pd.DataFrame(linhas_var), info


# --------------------------------------------------------------------------------------------
# Relatório
# --------------------------------------------------------------------------------------------
NOMES = {"neutro": "neutro (2013/14)", "fraco": "fraco (2018/19)", "forte": "forte (2015/16)",
         "la nina": "La Niña (2010/11)"}
TITULOS = {"completa": "completa", "mesmas_estacoes": "mesmas estações"}
ESQUEMAS = {"mes_inteiro": "mês inteiro (exato)", "estacao_mes": "estação-mês (Monte Carlo)",
            "dentro_do_mes": "dentro do mês (Monte Carlo)"}


def f(valor, casas=3):
    return "—" if pd.isna(valor) else f"{valor:.{casas}f}".replace(".", ",").replace("-", "−")


def p_minimo(p):
    """Menor p possível sem zeros sobrando: 0,03125 ou 0,000001."""
    return ("%.6f" % p).rstrip("0").replace(".", ",")


def fp(p):
    """p-valor com 4 casas; abaixo de 0,0001, como "< 0,0001" (o menor p de Monte Carlo é 1e-6, nunca zero)."""
    return "—" if pd.isna(p) else ("< 0,0001" if p < 0.0001 else f(p, 4))


def relatorio(dist, testes, pares, variaveis, sens, infos):
    linhas = [
        "# Relatório da etapa 6: distância entre centroides",
        "",
        "Gerado por `scripts/distancia_centroides.py`. Explicação completa em "
        "`docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md`.",
        "",
        f"Parâmetros: {N_PERMUTACOES} permutações (Monte Carlo), {N_BOOTSTRAP} reamostras de bootstrap, "
        f"semente {SEMENTE}, intervalos de {int(NIVEL * 100)} %.",
        "",
        "Distâncias nas 5 anomalias padronizadas (média 0 e desvio padrão 1 em cada versão). "
        "O p-valor ajustado (Holm) considera as 3 respostas possíveis (neutro, fraco e forte); "
        "a La Niña é contraste e fica sem ajuste.",
    ]
    for curto in VERSOES:
        info = infos[curto]
        linhas += [
            "",
            f"## Versão {TITULOS[curto]}",
            "",
            f"{info['linhas']} linhas, {info['estacoes']} estações, meses {info['meses']}. "
            f"Reamostras de bootstrap descartadas (sem linha de alguma temporada): {info['descartadas']}.",
            "",
            "### Distância de 2026/27 a cada temporada",
            "",
            "| Temporada | Linhas | Distância | IC 95 % (bootstrap) | Mais próxima entre as respostas (% das reamostras) |",
            "|---|---|---|---|---|",
        ]
        for _, r in dist[dist["versao"] == curto].iterrows():
            linhas.append(
                f"| {NOMES[r['referencia']]} | {r['linhas_referencia']} | {f(r['distancia'])} | "
                f"{f(r['ic95_inferior'])} a {f(r['ic95_superior'])} | {f(r['freq_mais_proxima_pct'], 1)} |"
            )
        linhas += ["", "### Testes de permutação", "",
                   "| Temporada | Esquema | Permutações | Menor p possível | p | p ajustado (Holm) |",
                   "|---|---|---|---|---|---|"]
        for _, r in testes[testes["versao"] == curto].iterrows():
            linhas.append(
                f"| {NOMES[r['referencia']]} | {ESQUEMAS[r['esquema']]} | {r['n_permutacoes']} | "
                f"{p_minimo(r['p_minimo_possivel'])} | {fp(r['p'])} | {fp(r['p_holm'])} |"
            )
        linhas += ["", "### 2026/27 está mais perto de A do que de B?", "",
                   "Diferença negativa: 2026/27 mais perto de A.", "",
                   "| A | B | Distância A − B | IC 95 % (bootstrap) | A mais perto (% das reamostras) |",
                   "|---|---|---|---|---|"]
        for _, r in pares[pares["versao"] == curto].iterrows():
            linhas.append(
                f"| {NOMES[r['referencia_a']]} | {NOMES[r['referencia_b']]} | {f(r['distancia_a_menos_b'])} | "
                f"{f(r['ic95_inferior'])} a {f(r['ic95_superior'])} | {f(r['freq_a_mais_perto_pct'], 1)} |"
            )
        linhas += ["", "### Diferença entre os centroides (2026/27 − temporada), por variável", "",
                   "Em unidades originais da anomalia; entre parênteses, a parcela da distância ao quadrado.", "",
                   "| Temporada | " + " | ".join(VARIAVEIS) + " |", "|---" * (len(VARIAVEIS) + 1) + "|"]
        v = variaveis[variaveis["versao"] == curto]
        for ref in REFERENCIAS:
            vr = v[v["referencia"] == ref].set_index("variavel")
            celulas = [f"{f(vr.loc[c, 'diferenca'], 2)} ({f(vr.loc[c, 'parcela_distancia_pct'], 0)} %)"
                       for c in VARIAVEIS]
            linhas.append(f"| {NOMES[ref]} | " + " | ".join(celulas) + " |")
        linhas += ["", "Desvios padrão usados na padronização (populacionais): " + "; ".join(
            f"{c} {f(d, 2)}" for c, d in zip(VARIAVEIS, info["desvio"])) + "."]
        s = sens[sens["versao"] == curto]
        linhas += ["", "### Sensibilidade", "",
                   "Distância de 2026/27 a cada temporada retirando linhas ou a umidade (padronização da versão "
                   "inteira) e resposta possível mais próxima.", "",
                   "| Cenário | " + " | ".join(NOMES[r] for r in REFERENCIAS) + " | Mais próxima |",
                   "|---" * (len(REFERENCIAS) + 2) + "|"]
        e_boot = s["cenario"].str.startswith("bootstrap por mês")
        for cenario, c in s[~e_boot].groupby("cenario", sort=False):
            c = c.set_index("referencia")
            linhas.append(f"| {cenario} | " + " | ".join(f(c.loc[r, "distancia"]) for r in REFERENCIAS)
                          + f" | {NOMES[c['mais_proxima'].iloc[0]]} |")
        b = s[e_boot].set_index("referencia")
        linhas += ["", f"Bootstrap por mês ({info['boot_mes']['metodo']}, {info['boot_mes']['sequencias']} sequências de meses, "
                   f"{info['boot_mes']['descartadas']} descartadas): "
                   + "; ".join(f"{NOMES[r]} {f(b.loc[r, 'ic95_inferior'])} a {f(b.loc[r, 'ic95_superior'])}"
                               for r in REFERENCIAS)
                   + ". Mais próxima entre as respostas: "
                   + "; ".join(f"{NOMES[r]} {f(b.loc[r, 'freq_mais_proxima_pct'], 1)} %" for r in RESPOSTAS) + "."]
    return "\n".join(linhas) + "\n"


# --------------------------------------------------------------------------------------------
def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    resultados = {nome: [] for nome in ["dist", "testes", "pares", "variaveis", "sens"]}
    infos = {}
    for n, (curto, df) in enumerate(carregar().items()):
        dist, testes, pares, variaveis, info = analisar(curto, df, n)
        sens, info["boot_mes"] = sensibilidade(curto, df)
        for nome, tabela in zip(resultados, [dist, testes, pares, variaveis, sens]):
            resultados[nome].append(tabela)
        infos[curto] = info
    dist, testes, pares, variaveis, sens = (pd.concat(t, ignore_index=True) for t in resultados.values())

    formato = "%.5f"
    dist.to_csv(SAIDA / "distancias.csv", index=False, float_format=formato)
    testes.to_csv(SAIDA / "testes_permutacao.csv", index=False, float_format="%.7f")  # p chega a 1e-6
    pares.to_csv(SAIDA / "diferencas_entre_referencias.csv", index=False, float_format=formato)
    variaveis.to_csv(SAIDA / "diferencas_por_variavel.csv", index=False, float_format=formato)
    sens.to_csv(SAIDA / "sensibilidade.csv", index=False, float_format=formato)
    (SAIDA / "relatorio_distancias.md").write_text(relatorio(dist, testes, pares, variaveis, sens, infos),
                                                    encoding="utf-8")

    for curto in VERSOES:
        d = dist[dist["versao"] == curto]
        texto = " | ".join(f"{r.referencia} {r.distancia:.3f}" for r in d.itertuples())
        print(f"{curto}: {infos[curto]['linhas']} linhas | distância de 2026/27: {texto}")
    print(f"-> {SAIDA}")


if __name__ == "__main__":
    main()
