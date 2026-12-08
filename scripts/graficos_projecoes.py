"""Gráficos de projeção (PCA e Isomap) redesenhados a partir das coordenadas do ReduzLab.

Lê as coordenadas exatamente como a plataforma as exportou (graficos/PCA.html, graficos/ISOMAP.html,
"graficos/PCA Mesmas Estações.html" e "graficos/ISOMAP Mesmas Estações.html", gráficos Plotly)
e só redesenha: nenhuma coordenada é recalculada.

Para facilitar a leitura, cada gráfico mostra:
- os pontos das temporadas de referência, pequenos e claros, nas cores da plataforma;
- os pontos de 2026/27, em preto, por cima;
- para cada temporada de referência, uma elipse com cerca de metade dos pontos (elipse de
  covariância que conteria 50 % dos pontos numa distribuição normal);
- o centroide de cada temporada (marcador grande).
Os gráficos da versão completa têm legenda acima do gráfico; os da versão mesmas estações são
menores, para ficarem lado a lado, e usam as mesmas cores e formas, sem legenda própria.

Ao final, mostra na tela as contagens usadas na descrição dos gráficos: quantos pontos de cada
temporada passam do maior valor do eixo 1 entre La Niña, neutro e fraco, a fração de pontos com
eixo 2 positivo e o centroide de cada temporada.

Uso (depois de gerar os gráficos no ReduzLab; README, seção 3):
    python scripts/graficos_projecoes.py

Grava em <ENOS>/graficos/projecoes/ (PNG, para ver, e PDF): projecao_pca, projecao_isomap,
projecao_pca_mesmas e projecao_isomap_mesmas.
Requer numpy e matplotlib (versões do requirements.txt).
"""
import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "graficos" / "projecoes"

# nome na plataforma -> (rótulo, cor da plataforma, marcador do centroide)
TEMPORADAS = {
    "la nina": ("La Niña (2010/11)", "#00a3c4", "D"),
    "neutro": ("Neutro (2013/14)", "#6a1bb0", "o"),
    "fraco": ("El Niño fraco (2018/19)", "#f2b600", "s"),
    "forte": ("El Niño forte (2015/16)", "#d7191c", "^"),
    "em estudo": ("2026/27 (em estudo)", "#1a1a1a", "*"),
}
ESCALA_50 = np.sqrt(-2 * np.log(0.5))  # raio (em desvios) que contém 50 % de uma normal 2D


def ler_plotly(arquivo):
    """Coordenadas (x, y) de cada série de um gráfico Plotly salvo em HTML."""
    texto = arquivo.read_text(encoding="utf-8")
    trecho = texto[texto.rfind("Plotly.newPlot("):]
    series, _ = json.JSONDecoder().raw_decode(trecho[trecho.find("["):])
    pontos = {}
    for s in series:
        xy = []
        for eixo in ("x", "y"):
            v = s[eixo]
            if isinstance(v, dict):  # vetor binário do Plotly
                v = np.frombuffer(base64.b64decode(v["bdata"]), dtype=v["dtype"])
            xy.append(np.asarray(v, dtype=float))
        pontos[s["name"]] = np.column_stack(xy)
    return pontos


def elipse(p, cor, estilo):
    """Elipse de covariância com ~50 % dos pontos; devolve também a fração observada dentro dela."""
    centro = p.mean(axis=0)
    cov = np.cov(p, rowvar=False)
    autovalores, autovetores = np.linalg.eigh(cov)
    angulo = np.degrees(np.arctan2(autovetores[1, 1], autovetores[0, 1]))
    largura, altura = 2 * ESCALA_50 * np.sqrt(autovalores[::-1])
    d = p - centro
    dentro = np.einsum("ij,jk,ik->i", d, np.linalg.inv(cov), d) <= ESCALA_50 ** 2
    return Ellipse(centro, largura, altura, angle=angulo, fill=False, edgecolor=cor,
                   linewidth=1.6, linestyle=estilo, zorder=4), dentro.mean()


def figura(pontos, rotulo_x, rotulo_y, saida, tamanho_fig=(4.6, 3.9), legenda=True, fonte_eixo=8):
    fig, ax = plt.subplots(figsize=tamanho_fig)
    # pontos: referências claras atrás, 2026/27 escuro na frente
    for nome, (_, cor, _) in TEMPORADAS.items():
        p = pontos[nome]
        if nome == "em estudo":
            ax.scatter(p[:, 0], p[:, 1], s=8, color=cor, alpha=0.8, linewidths=0, zorder=3)
        else:
            ax.scatter(p[:, 0], p[:, 1], s=4, color=cor, alpha=0.2, linewidths=0, zorder=2)
    # elipses (só das referências) e centroides
    fracoes = {}
    alcas = []
    for nome, (rotulo, cor, marca) in TEMPORADAS.items():
        p = pontos[nome]
        c = p.mean(axis=0)
        tamanho = 150 if marca == "*" else 60
        if nome != "em estudo":
            e, fracoes[nome] = elipse(p, cor, "-")
            ax.add_patch(e)
        ax.scatter(*c, s=tamanho, marker=marca, color=cor, edgecolors="black",
                   linewidths=0.7, zorder=6)
        alcas.append(plt.Line2D([], [], color=cor, linewidth=0 if nome == "em estudo" else 1.4,
                                marker=marca, markersize=9 if marca == "*" else 6,
                                markerfacecolor=cor, markeredgecolor="black",
                                markeredgewidth=0.6, label=rotulo))
    alcas.append(plt.Line2D([], [], color="#1a1a1a", linewidth=0, marker="o", markersize=3,
                            label="estações-mês de 2026/27"))
    if legenda:
        fig.legend(handles=alcas, loc="upper center", ncol=3, fontsize=7, frameon=False,
                   handlelength=1.8, columnspacing=1.0, handletextpad=0.4)
    ax.set_xlabel(rotulo_x, fontsize=fonte_eixo)
    ax.set_ylabel(rotulo_y, fontsize=fonte_eixo)
    virgula = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    ax.xaxis.set_major_formatter(virgula)
    ax.yaxis.set_major_formatter(virgula)
    ax.tick_params(labelsize=7, length=2, color="#999999")
    ax.grid(color="#ececec", linewidth=0.5, zorder=0)
    ax.axhline(0, color="#bbbbbb", linewidth=0.6, zorder=1)
    ax.axvline(0, color="#bbbbbb", linewidth=0.6, zorder=1)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#999999")
    ax.set_aspect("equal", adjustable="datalim")
    fig.tight_layout(rect=(0, 0, 1, 0.9 if legenda else 1))
    fig.savefig(saida, metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(saida.with_suffix(".png"), dpi=220)
    plt.close(fig)
    print("gravado:", saida)
    print("  fração dos pontos dentro da elipse:",
          {k: f"{100 * v:.0f} %" for k, v in fracoes.items()})


def contagens(graficos):
    """Contagens usadas na descrição dos gráficos: pontos além do maior valor do eixo 1
    entre La Niña, neutro e fraco, e fração de pontos com eixo 2 positivo."""
    for nome, pontos in graficos:
        limite = max(pontos[k][:, 0].max() for k in ("la nina", "neutro", "fraco"))
        print(f"{nome}: maior eixo 1 entre La Niña, neutro e fraco = {limite:.2f}")
        for k, p in pontos.items():
            print(f"  {k:10s} n={len(p):3d}  eixo 1 > limite: {(p[:, 0] > limite).sum():3d}"
                  f"  eixo 2 > 0: {100 * (p[:, 1] > 0).mean():.0f} %"
                  f"  centroide: ({p[:, 0].mean():.2f}, {p[:, 1].mean():.2f})")


def main():
    g = RAIZ / "graficos"
    PASTA.mkdir(parents=True, exist_ok=True)
    pca = ler_plotly(g / "PCA.html")
    iso = ler_plotly(g / "ISOMAP.html")
    pca_m = ler_plotly(g / "PCA Mesmas Estações.html")
    iso_m = ler_plotly(g / "ISOMAP Mesmas Estações.html")
    figura(pca,
           "Componente 1 (39,4 %): mais quente e pressão mais baixa →",
           "Componente 2 (36,4 %): mais úmido e chuvoso →",
           PASTA / "projecao_pca.pdf")
    figura(iso, "Isomap 1", "Isomap 2", PASTA / "projecao_isomap.pdf")
    # versão mesmas estações: metade da largura do texto, sem legenda (mesma convenção)
    pequena = dict(tamanho_fig=(3.05, 2.85), legenda=False, fonte_eixo=7)
    figura(pca_m, "Comp. 1 (38,7 %): mais quente, pressão menor →",
           "Comp. 2 (33,7 %): mais úmido e chuvoso →", PASTA / "projecao_pca_mesmas.pdf", **pequena)
    figura(iso_m, "Isomap 1", "Isomap 2", PASTA / "projecao_isomap_mesmas.pdf", **pequena)
    contagens([("PCA completa", pca), ("Isomap completa", iso),
               ("PCA mesmas estações", pca_m), ("Isomap mesmas estações", iso_m)])


if __name__ == "__main__":
    main()
