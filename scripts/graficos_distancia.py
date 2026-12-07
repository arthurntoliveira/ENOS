"""Gráficos da etapa 6: mostram as distâncias entre centroides e os testes de permutação.

Documentação completa: docs/06_distancia_centroides/DISTANCIA_CENTROIDES.md (seção 13)

Não calcula nada novo: importa scripts/distancia_centroides.py e desenha os mesmos números
(mesma seleção, mesma padronização, mesmos sorteios com a mesma semente).

Gráficos (cada um em PNG, para ver, e em PDF, para o artigo):
  1_centroides_pca          os pontos e os centroides de cada temporada no plano da PCA
  2_distancias              distância de 2026/27 a cada temporada, com o intervalo de 95 %
  3_distribuicao_acaso      distâncias obtidas trocando os rótulos x distância observada (p-valor)
  4_diferencas_por_variavel quanto 2026/27 difere de cada temporada em cada anomalia

Uso (depois de scripts/limpeza_reduzlab.py):
    python scripts/graficos_distancia.py

Grava em <ENOS>/graficos/distancia_centroides/
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")  # só grava arquivos, não abre janela
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distancia_centroides as dc  # noqa: E402

SAIDA = dc.ENOS / "graficos" / "distancia_centroides"

# Cores: paleta de referência da skill de visualização usada na preparação (slots 1 e 2, que a
# documentação dela valida para daltonismo em todos os pares) + tintas neutras para texto e eixos.
AZUL = "#257de0"  # 2026/27 (gráfico 1), versão completa (gráficos 2 a 4)
LARANJA = "#f47230"  # versão mesmas estações
TINTA = "#191919"  # texto principal, centroides das referências, linha da distância observada
TINTA_2 = "#666666"  # textos secundários
GRADE = "#e7e7e7"
EIXO = "#c2c2c2"
CINZA_PONTOS = "#bdbdbd"  # pontos das temporadas de referência e da La Niña

NOMES = {"neutro": "neutro (2013/14)", "fraco": "fraco (2018/19)", "forte": "forte (2015/16)",
         "la nina": "La Niña (2010/11)", "em estudo": "2026/27"}
MARCADORES = {"neutro": "o", "fraco": "s", "forte": "^", "la nina": "D"}
VERSOES = {"completa": ("Versão completa", AZUL, "o"), "mesmas_estacoes": ("Versão mesmas estações", LARANJA, "s")}
ESQUEMAS = [  # (versão, esquema, título da linha no gráfico 3)
    ("mesmas_estacoes", "mes_inteiro", "Mesmas estações,\ntroca do mês inteiro\n(exato; principal)"),
    ("mesmas_estacoes", "estacao_mes", "Mesmas estações,\ntroca por estação-mês\n(Monte Carlo)"),
    ("completa", "dentro_do_mes", "Completa,\nembaralhamento dentro do mês\n(Monte Carlo)"),
]
VARIAVEIS = {"anom_chuva_mm_dia": ("Chuva", "mm/dia"), "anom_tmax_c": ("Tmáx", "°C"),
             "anom_tmin_c": ("Tmín", "°C"), "anom_ur_pct": ("Umidade", "p.p."),
             "anom_pressao_hpa": ("Pressão", "hPa")}


def num(valor, casas=2):
    """Número com vírgula decimal e sinal de menos tipográfico."""
    return f"{valor:.{casas}f}".replace(".", ",").replace("-", "−")


def valor_p(p):
    """p com 3 casas; abaixo de 0,01, com 4; abaixo de 0,0001, "< 0,0001" (o menor p de Monte Carlo é 1e-6, nunca zero)."""
    return "< 0,0001" if p < 0.0001 else num(p, 3 if p >= 0.01 else 4)


def igual_p(p):
    """Texto que vem depois de "p": "= 0,156" ou "< 0,0001"."""
    texto = valor_p(p)
    return texto if texto.startswith("<") else f"= {texto}"


VIRGULA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))


def estilo():
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": EIXO, "axes.labelcolor": TINTA_2, "axes.titlecolor": TINTA,
        "xtick.color": TINTA_2, "ytick.color": TINTA_2, "text.color": TINTA,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "legend.frameon": False,
        "pdf.fonttype": 42,  # texto do PDF continua texto (selecionável)
    })


def gravar(fig, nome):
    """PNG para ver e PDF para o artigo, sem data no arquivo (mesmos bytes a cada rodada)."""
    fig.savefig(SAIDA / f"{nome}.png", dpi=200, bbox_inches="tight", metadata={"Software": None})
    fig.savefig(SAIDA / f"{nome}.pdf", bbox_inches="tight", metadata={"CreationDate": None, "Producer": None})
    plt.close(fig)


def pca(x):
    """PCA pela decomposição em valores singulares, com a convenção de sinal do scikit-learn
    (em cada componente, o maior peso em valor absoluto fica positivo). Com essa convenção, as
    coordenadas coincidem com as do gráfico de PCA do ReduzLab (conferido em 05/12/2026)."""
    _, s, vt = np.linalg.svd(x, full_matrices=False)
    vt = vt * np.sign(vt[np.arange(len(vt)), np.argmax(np.abs(vt), axis=1)])[:, None]
    return x @ vt.T, s**2 / np.sum(s**2)


# --------------------------------------------------------------------------------------------
def grafico_centroides(dados, resultados):
    """Linha de cima: todos os pontos. Linha de baixo: ampliação só dos centroides, com as distâncias."""
    fig, eixos = plt.subplots(2, 2, figsize=(11, 10), gridspec_kw={"height_ratios": [1.2, 1]})
    for col, (curto, (titulo, _, _)) in enumerate(VERSOES.items()):
        df, info = dados[curto], resultados[curto]["info"]
        dist = resultados[curto]["dist"].set_index("referencia")["distancia"]
        z, variancia = pca(info["x"])
        classe = df[dc.ROTULO].to_numpy()
        estudo = classe == dc.EM_ESTUDO
        centro_estudo = z[estudo, :2].mean(axis=0)
        centros = {ref: z[classe == ref, :2].mean(axis=0) for ref in dc.REFERENCIAS}

        # Linha de cima: todos os pontos e os centroides.
        ax = eixos[0, col]
        ax.scatter(z[~estudo, 0], z[~estudo, 1], s=8, color=CINZA_PONTOS, alpha=0.6, linewidths=0)
        ax.scatter(z[estudo, 0], z[estudo, 1], s=10, color=AZUL, alpha=0.8, linewidths=0)
        for ref, c in centros.items():
            ax.scatter(*c, s=55, marker=MARCADORES[ref], color=TINTA, edgecolors="white", linewidths=1.2, zorder=4)
        ax.scatter(*centro_estudo, s=200, marker="*", color=AZUL, edgecolors="white", linewidths=1.5, zorder=5)
        ax.set_title(f"{titulo} ({info['linhas']} linhas): todos os pontos")
        ax.text(0.01, 0.01, f"Os 2 componentes explicam {num(100 * variancia[:2].sum(), 1)} % da variância",
                transform=ax.transAxes, fontsize=7.5, color=TINTA_2)

        # Linha de baixo: ampliação dos centroides. A legenda dá o nome, D e a distância no plano.
        ax = eixos[1, col]
        for ref, c in centros.items():
            no_plano = float(np.linalg.norm(c - centro_estudo))
            ax.plot(*zip(centro_estudo, c), color=TINTA_2, linewidth=1, linestyle=(0, (3, 2)), zorder=2)
            ax.scatter(*c, s=80, marker=MARCADORES[ref], color=TINTA, edgecolors="white", linewidths=1.5,
                       zorder=4, label=f"{NOMES[ref]}: D = {num(dist[ref])} (no plano: {num(no_plano)})")
        ax.scatter(*centro_estudo, s=260, marker="*", color=AZUL, edgecolors="white", linewidths=1.5, zorder=5,
                   label="2026/27")
        ax.set_title(f"{titulo}: ampliação dos centroides")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), fontsize=8, ncol=1)
        ax.margins(0.2)

        for ax in eixos[:, col]:
            ax.set_aspect("equal", adjustable="datalim")  # mesma escala nos 2 eixos: distâncias sem distorção
            ax.set_xlabel(f"Componente 1 ({num(100 * variancia[0], 1)} % da variância)")
            ax.set_ylabel(f"Componente 2 ({num(100 * variancia[1], 1)} % da variância)")
            ax.xaxis.set_major_formatter(VIRGULA)
            ax.yaxis.set_major_formatter(VIRGULA)

    legenda = [
        Line2D([], [], marker="o", linestyle="", markersize=5, color=AZUL, label="estação-mês de 2026/27"),
        Line2D([], [], marker="o", linestyle="", markersize=5, color=CINZA_PONTOS, label="estação-mês das demais temporadas"),
        Line2D([], [], marker="*", linestyle="", markersize=12, color=AZUL, markeredgecolor="white", label="centroide de 2026/27"),
    ] + [Line2D([], [], marker=MARCADORES[r], linestyle="", markersize=7, color=TINTA, markeredgecolor="white",
                label=f"centroide: {NOMES[r]}") for r in dc.REFERENCIAS]
    fig.legend(handles=legenda, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.05), fontsize=8)
    fig.text(0.5, -0.05,
             "D: distância entre os centroides nas 5 anomalias padronizadas (etapa 6). \"No plano\": a mesma distância "
             "medida só nos 2 componentes do gráfico, sempre menor ou igual a D.",
             ha="center", fontsize=8, color=TINTA_2)
    fig.tight_layout()
    gravar(fig, "1_centroides_pca")


def grafico_distancias(resultados):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    posicoes = {ref: i for i, ref in enumerate(reversed(dc.REFERENCIAS))}
    deslocamento = {"completa": 0.15, "mesmas_estacoes": -0.15}
    for curto, (titulo, cor, marcador) in VERSOES.items():
        dist = resultados[curto]["dist"].set_index("referencia")
        for ref in dc.REFERENCIAS:
            r = dist.loc[ref]
            y = posicoes[ref] + deslocamento[curto]
            ax.plot([r["ic95_inferior"], r["ic95_superior"]], [y, y], color=cor, linewidth=2, solid_capstyle="round")
            ax.scatter(r["distancia"], y, s=45, marker=marcador, color=cor, edgecolors="white", linewidths=1.2, zorder=3)
            ax.annotate(num(r["distancia"]), (r["ic95_superior"], y), xytext=(5, 0), textcoords="offset points",
                        va="center", fontsize=7.5, color=TINTA_2)
        ax.scatter([], [], s=45, marker=marcador, color=cor, label=f"{titulo}: distância e intervalo de 95 % (bootstrap)")
    ax.axhline(posicoes["la nina"] + 0.5, color=EIXO, linewidth=0.8)
    ax.set_yticks(list(posicoes.values()))
    ax.set_yticklabels([NOMES[r] + ("\n(contraste)" if r == dc.CONTRASTE else "") for r in posicoes])
    ax.tick_params(axis="y", colors=TINTA, length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(left=0)
    ax.xaxis.set_major_formatter(VIRGULA)
    ax.set_xlabel("Distância ao centroide de 2026/27 (em desvios padrão; menor = mais parecido)")
    ax.set_title("Distância entre o centroide de 2026/27 e o de cada temporada", loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1, fontsize=8)
    fig.tight_layout()
    gravar(fig, "2_distancias")


def grafico_acaso(resultados):
    fig, eixos = plt.subplots(len(ESQUEMAS), len(dc.REFERENCIAS), figsize=(12, 7.5), sharex="col")
    textos = []  # o texto é posto depois, quando o eixo x (compartilhado por coluna) já tem o limite final
    for i, (curto, esquema, titulo_linha) in enumerate(ESQUEMAS):
        testes = resultados[curto]["testes"].set_index(["referencia", "esquema"])
        dist = resultados[curto]["dist"].set_index("referencia")["distancia"]
        for j, ref in enumerate(dc.REFERENCIAS):
            ax = eixos[i, j]
            nula = resultados[curto]["info"]["nulas"][(ref, esquema)]
            d_obs = dist[ref]
            limite = max(nula.max(), d_obs) * 1.08
            pesos = np.full(len(nula), 100 / len(nula))  # eixo em % das trocas
            alturas, _, _ = ax.hist(nula, bins=np.linspace(0, limite, 25), weights=pesos, color=AZUL,
                                    edgecolor="white", linewidth=0.8)
            ax.set_ylim(0, alturas.max() * 1.6)  # espaço livre em cima para o texto
            ax.axvline(d_obs, color=TINTA, linewidth=2)
            t = testes.loc[(ref, esquema)]
            texto = f"observada = {num(d_obs)}\np {igual_p(t['p'])}"
            if not np.isnan(t["p_holm"]):
                texto += f"\np (Holm) {igual_p(t['p_holm'])}"
            # Texto do lado oposto ao da linha observada, para não cobri-la.
            textos.append((ax, d_obs, texto))
            ax.xaxis.set_major_formatter(VIRGULA)
            ax.yaxis.set_major_formatter(VIRGULA)
            if i == 0:
                ax.set_title(f"2026/27 × {NOMES[ref]}", fontsize=9)
            if j == 0:
                ax.set_ylabel(f"{titulo_linha}\n\n% das trocas", fontsize=8)
            if i == len(ESQUEMAS) - 1:
                ax.set_xlabel("Distância (desvios padrão)")
    for ax, d_obs, texto in textos:
        # Texto do lado oposto ao da linha observada, para não cobri-la.
        x_min, x_max = ax.get_xlim()
        direita = (d_obs - x_min) / (x_max - x_min) < 0.5
        ax.text(0.97 if direita else 0.03, 0.96, texto, transform=ax.transAxes, va="top", fontsize=7.5,
                ha="right" if direita else "left")
    fig.suptitle("Distância observada (linha preta) × distâncias obtidas trocando os rótulos ao acaso (barras)",
                 x=0.01, ha="left", fontsize=10)
    m = len(resultados["mesmas_estacoes"]["info"]["meses"])
    fig.text(0.01, -0.02,
             "p = fração das trocas com distância maior ou igual à observada. Linha preta no meio das barras: "
             "distância comum sob o acaso (p alto); na ponta direita: rara (p baixo).\n"
             f"Na primeira linha há só {2 ** m} trocas possíveis ({2 ** (m - 1)} distâncias distintas): com {m} meses, "
             f"o menor p possível é 1/{2 ** (m - 1)}. Holm só nas 3 respostas possíveis; a La Niña é contraste.",
             fontsize=7.5, color=TINTA_2)
    fig.tight_layout()
    gravar(fig, "3_distribuicao_acaso")


def grafico_variaveis(resultados):
    fig, eixos = plt.subplots(1, len(dc.REFERENCIAS), figsize=(13, 3.8), sharey=True, sharex=True)
    nomes_var = list(VARIAVEIS)
    posicoes = np.arange(len(nomes_var))[::-1]
    deslocamento = {"completa": 0.19, "mesmas_estacoes": -0.19}
    for ax, ref in zip(eixos, dc.REFERENCIAS):
        for curto, (titulo, cor, _) in VERSOES.items():
            v = resultados[curto]["variaveis"].set_index(["referencia", "variavel"])
            for k, var in enumerate(nomes_var):
                r = v.loc[(ref, var)]
                y = posicoes[k] + deslocamento[curto]
                ax.barh(y, r["diferenca_padronizada"], height=0.34, color=cor, edgecolor="white", linewidth=1)
                lado = 1 if r["diferenca_padronizada"] >= 0 else -1
                ax.annotate(num(r["diferenca"]), (r["diferenca_padronizada"], y), xytext=(3 * lado, 0),
                            textcoords="offset points", ha="left" if lado > 0 else "right", va="center",
                            fontsize=6.5, color=TINTA_2)
        ax.axvline(0, color=EIXO, linewidth=1)
        ax.set_title(f"2026/27 − {NOMES[ref]}", fontsize=9)
        ax.grid(axis="y", visible=False)
        ax.xaxis.set_major_formatter(VIRGULA)
        ax.set_xlabel("Diferença (desvios padrão)")
        ax.margins(x=0.25)
        ax.tick_params(axis="y", length=0)
    eixos[0].set_yticks(posicoes)
    eixos[0].set_yticklabels([f"{VARIAVEIS[c][0]} ({VARIAVEIS[c][1]})" for c in nomes_var])
    eixos[0].tick_params(axis="y", colors=TINTA, length=0)
    legenda = [Line2D([], [], color=cor, linewidth=6, label=titulo) for titulo, cor, _ in VERSOES.values()]
    fig.legend(handles=legenda, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.06), fontsize=8)
    fig.text(0.01, -0.06,
             "Barras: diferença entre os centroides em desvios padrão (a escala da distância D). Números: a mesma "
             "diferença na unidade original da anomalia. Positivo: 2026/27 acima da temporada.",
             fontsize=7.5, color=TINTA_2)
    fig.tight_layout()
    gravar(fig, "4_diferencas_por_variavel")


# --------------------------------------------------------------------------------------------
def main():
    estilo()
    SAIDA.mkdir(parents=True, exist_ok=True)
    dados = dc.carregar()
    resultados = {}
    for n, (curto, df) in enumerate(dados.items()):  # mesma ordem e mesmas sementes da etapa 6
        dist, testes, pares, variaveis, info = dc.analisar(curto, df, n)
        resultados[curto] = {"dist": dist, "testes": testes, "variaveis": variaveis, "info": info}

    grafico_centroides(dados, resultados)
    grafico_distancias(resultados)
    grafico_acaso(resultados)
    grafico_variaveis(resultados)
    print(f"4 gráficos (PNG e PDF) -> {SAIDA}")


if __name__ == "__main__":
    main()
