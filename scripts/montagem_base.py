"""Montagem da base: base diária limpa -> tabela mensal única para a redução de dimensionalidade.

Documentação completa: docs/04_montagem_base/MONTAGEM_BASE.md

O que faz:
  0. Confere a pressão de cada estação-mês contra as vizinhas (até 150 km). Nos meses marcados, sai só
     a pressão (sensor com defeito) ou, se o cabeçalho mostra que a estação mudou de lugar, o mês inteiro.
  1. Completa o calendário de cada estação na janela de cada evento (dia sem linha = dia sem medição).
  2. Calcula o valor mensal de cada variável pela média dos dias medidos, com a "regra 3/5" da OMM
     (WMO/TD-No. 341, 1989): o mês não é calculado se faltarem mais de 5 dias no total
     ou mais de 3 dias seguidos. A chuva entra como média diária (mm/dia) sobre os dias medidos.
  3. Calcula a normal de cada estação e mês do ano pela média dos 3 eventos de referência
     (exige o mês válido nos 3). A La Niña de contraste (2010/11) e o evento em estudo (2026/27)
     não entram na normal: são comparados com ela.
  4. Calcula a anomalia = valor do mês - normal.
  5. Junta o RONI e o ONI do trimestre centrado no mês (rótulos, nunca variáveis da análise).

Uso:
    python scripts/montagem_base.py

Lê  <ENOS>/dados_processados/limpeza/base_diaria_limpa.csv e <ENOS>/dados_brutos/indices_enos/
Grava em <ENOS>/dados_processados/montagem_base:
    base_analise.csv        tabela final: uma linha por estação x mês x evento, com rótulos e anomalias
    mensal_completo.csv     todos os meses de todas as estações, válidos ou não, com contagem de falhas
    normais_referencia.csv  normal de cada estação e mês do ano (média dos 3 eventos de referência)
    estacoes.csv            metadados de cada estação em cada evento e diferenças entre eventos
    pressao_pares.csv       comparações de pressão entre estações vizinhas, por mês
    pressao_marcados.csv    estações-mês marcadas pela conferência da pressão e o que saiu de cada uma
    relatorio_montagem.md   contagens geradas automaticamente
"""
from pathlib import Path

import numpy as np
import pandas as pd

ENOS = Path(__file__).resolve().parents[1]
ENTRADA = ENOS / "dados_processados" / "limpeza" / "base_diaria_limpa.csv"
INDICES = ENOS / "dados_brutos" / "indices_enos"
SAIDA = ENOS / "dados_processados" / "montagem_base"

# Janela de cada evento (horário local). Para o evento em estudo, a janela é cortada no fim do
# último mês com dados publicados.
JANELAS = {
    "2010/11": ("2010-06-01", "2011-05-31"),
    "2013/14": ("2013-06-01", "2014-05-31"),
    "2015/16": ("2015-06-01", "2016-05-31"),
    "2018/19": ("2018-06-01", "2019-05-31"),
    "2026/27": ("2026-06-01", "2027-05-31"),
}
REFERENCIA = ["2013/14", "2015/16", "2018/19"]   # só estes entram na normal
EM_ESTUDO = "2026/27"
# La Niña de contraste: avaliada contra a normal dos 3 eventos de referência, como 2026/27, sem entrar
# no cálculo dela ("opção B", docs/04_montagem_base/MONTAGEM_BASE.md, seção 6.3)
CONTRASTE = "2010/11"

# Regra 3/5 da OMM (WMO/TD-No. 341, 1989, seção V.1)
MAX_FALTAS = 5
MAX_FALTAS_SEGUIDAS = 3

# coluna diária -> nome da variável mensal
VARIAVEIS = {
    "precip_mm": "chuva_mm_dia",
    "tmax_c": "tmax_c",
    "tmin_c": "tmin_c",
    "ur_pct": "ur_pct",
    "pressao_hpa": "pressao_hpa",
}
CASAS = {"chuva_mm_dia": 2, "tmax_c": 2, "tmin_c": 2, "ur_pct": 1, "pressao_hpa": 1}
TRIMESTRES = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
CLASSE = {"2010/11": "la nina", "2013/14": "neutro", "2015/16": "forte", "2018/19": "fraco", "2026/27": "em estudo"}

# Mudança de local: distância e altitude entre cabeçalhos de eventos diferentes
LIMITE_DIST_KM = 1.0
LIMITE_ALT_M = 10.0

# Conferência da pressão entre estações vizinhas (pares), ver MONTAGEM_BASE.md seção 4
RAIO_PRESSAO_KM = 150        # vizinhas consideradas
MIN_DIAS_HIST = 60           # dias em comum nos eventos de referência para o par ter histórico
MIN_DIAS_HIST_MES = 20       # dias do mesmo mês do ano no histórico para usar o histórico do mês
MIN_DIAS_MES = 10            # dias em comum no mês avaliado
MIN_PARES = 2                # vizinhas necessárias para julgar uma estação
LIMITE_PRESSAO_HPA = 2.5     # desvio máximo aceito (mediana entre os pares)


# ------------------------------------------------------------------ 0. conferência da pressão (pares de vizinhas)
def distancia_km(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def conferencia_pressao(b, est):
    """Compara a diferença diária de pressão entre estações vizinhas com a diferença histórica do par
    (eventos de referência). Um sensor desregulado ou uma estação que mudou de lugar aparece como um
    desvio constante em relação a todas as vizinhas. Retorna os pares avaliados e as estação-mês marcadas."""
    P = b.pivot_table(index="data", columns="codigo", values="pressao_hpa")
    evento_do_dia = b.drop_duplicates("data").set_index("data").evento
    dias_ref = evento_do_dia[evento_do_dia.isin(REFERENCIA)].index
    pos = est.sort_values("evento").drop_duplicates("codigo", keep="last").set_index("codigo")
    pos = pos.loc[[c for c in pos.index if c in P.columns]]
    D = pd.DataFrame(distancia_km(pos.latitude.values[:, None], pos.longitude.values[:, None],
                                  pos.latitude.values[None, :], pos.longitude.values[None, :]),
                     index=pos.index, columns=pos.index)
    pares = []
    for s in pos.index:
        viz = D.loc[s][(D.loc[s] > 0) & (D.loc[s] <= RAIO_PRESSAO_KM)].index
        for k in viz:
            d = (P[s] - P[k]).dropna()
            hist_todo = d[d.index.isin(dias_ref)]
            if len(hist_todo) < MIN_DIAS_HIST:
                continue
            ev = evento_do_dia.reindex(d.index).to_numpy()
            for (e, ano, mes), x in d.groupby([ev, d.index.year, d.index.month]):
                if len(x) < MIN_DIAS_MES:
                    continue
                h = hist_todo[hist_todo.index.month == mes]
                hist = h.median() if len(h) >= MIN_DIAS_HIST_MES else hist_todo.median()
                pares.append(dict(evento=e, ano=ano, mes=mes, codigo=s, vizinha=k, distancia_km=round(D.at[s, k], 1),
                                  dias=len(x), desvio_hpa=round(x.median() - hist, 2)))
    pares = pd.DataFrame(pares)

    # Iterativo: marca a pior estação do mês, tira das comparações e repete até nenhuma passar do limite
    marcados = []
    for (e, ano, mes), g in pares.groupby(["evento", "ano", "mes"]):
        fora = set()
        while True:
            h = g[~g.codigo.isin(fora) & ~g.vizinha.isin(fora)]
            r = h.groupby("codigo").agg(pares=("vizinha", "size"), desvio=("desvio_hpa", "median"))
            r = r[r.pares >= MIN_PARES]
            if r.empty or r.desvio.abs().max() <= LIMITE_PRESSAO_HPA:
                break
            c = r.desvio.abs().idxmax()
            fora.add(c)
            marcados.append(dict(evento=e, ano=ano, mes=mes, codigo=c, pares=int(r.at[c, "pares"]),
                                 desvio_hpa=round(float(r.at[c, "desvio"]), 2)))
    marcados = pd.DataFrame(marcados, columns=["evento", "ano", "mes", "codigo", "pares", "desvio_hpa"])

    # Mudou de lugar? cabeçalho do evento x cabeçalho do último evento de referência da estação
    ref = est[est.evento.isin(REFERENCIA)].sort_values("evento").drop_duplicates("codigo", keep="last").set_index("codigo")
    cab = est.set_index(["codigo", "evento"])

    def mudou(row):
        if row.codigo not in ref.index:
            return False
        a, r = cab.loc[(row.codigo, row.evento)], ref.loc[row.codigo]
        dist = distancia_km(a.latitude, a.longitude, r.latitude, r.longitude)
        if row.evento == ref.at[row.codigo, "evento"]:   # o próprio evento é a referência: compara com os outros
            outros = est[(est.codigo == row.codigo) & (est.evento != row.evento)]
            dist = max([distancia_km(a.latitude, a.longitude, o.latitude, o.longitude) for o in outros.itertuples()], default=0)
            dalt = max([abs(a.altitude - o.altitude) for o in outros.itertuples()], default=0)
        else:
            dalt = abs(a.altitude - r.altitude)
        return bool(dist > LIMITE_DIST_KM or dalt > LIMITE_ALT_M)

    marcados["mudou_de_lugar"] = marcados.apply(mudou, axis=1) if len(marcados) else []
    marcados["removido"] = np.where(marcados.mudou_de_lugar, "todas as variáveis do mês", "só a pressão do mês")
    return pares, marcados


def aplicar_conferencia(b, marcados):
    b = b.copy()
    chave = pd.MultiIndex.from_arrays([b.evento, b.codigo, b.data.dt.year, b.data.dt.month])
    for tudo, cols in ((False, ["pressao_hpa"]), (True, list(VARIAVEIS))):
        sel = marcados[marcados.mudou_de_lugar == tudo]
        alvo = pd.MultiIndex.from_arrays([sel.evento, sel.codigo, sel.ano, sel.mes])
        b.loc[chave.isin(alvo), cols] = np.nan
    return b


# ------------------------------------------------------------------ 1. calendário completo
def calendario(b):
    partes = []
    for ev, (ini, fim) in JANELAS.items():
        x = b[b.evento == ev]
        if x.empty:
            continue
        fim = min(pd.Timestamp(fim), x.data.max() + pd.offsets.MonthEnd(0))
        dias = pd.date_range(ini, fim, freq="D")
        grade = pd.MultiIndex.from_product([[ev], sorted(x.codigo.unique()), dias],
                                           names=["evento", "codigo", "data"]).to_frame(index=False)
        partes.append(grade.merge(x[["evento", "codigo", "data", *VARIAVEIS]], how="left",
                                  on=["evento", "codigo", "data"]))
    cal = pd.concat(partes, ignore_index=True).sort_values(["evento", "codigo", "data"]).reset_index(drop=True)
    cal["ano"] = cal.data.dt.year
    cal["mes"] = cal.data.dt.month
    return cal


# ------------------------------------------------------------------ 2. valores mensais (regra 3/5)
def mensal(cal):
    chaves = ["evento", "codigo", "ano", "mes"]
    grupo = cal.groupby(chaves, sort=False).ngroup()
    m = cal.groupby(chaves, sort=False).size().rename("dias_no_mes").reset_index()
    for col, nome in VARIAVEIS.items():
        falta = cal[col].isna()
        nova = (falta != falta.shift()) | (grupo != grupo.shift())
        seq_id = nova.cumsum()
        tam = seq_id.map(seq_id.value_counts()).where(falta, 0)
        media = cal[col].groupby(grupo).mean().to_numpy()
        faltas = falta.groupby(grupo).sum().to_numpy()
        seguidas = tam.groupby(grupo).max().to_numpy()
        valido = (faltas <= MAX_FALTAS) & (seguidas <= MAX_FALTAS_SEGUIDAS)
        m[nome] = np.where(valido, media, np.nan)   # precisão total; arredonda só ao gravar
        m[f"faltas_{nome}"] = faltas
        m[f"seguidas_{nome}"] = seguidas
    m["mes_valido"] = m[list(VARIAVEIS.values())].notna().all(axis=1)
    return m


# ------------------------------------------------------------------ 3. normais (3 eventos de referência)
def normais(m):
    r = m[m.evento.isin(REFERENCIA) & m.mes_valido]
    g = r.groupby(["codigo", "mes"])
    n = g[list(VARIAVEIS.values())].mean()
    n["n_eventos"] = g.size()
    n = n[n.n_eventos == len(REFERENCIA)].drop(columns="n_eventos")
    return n.add_prefix("normal_").reset_index()


def arredondar(df, prefixo="", extra=0):
    """Arredonda as variáveis só na hora de gravar (os cálculos usam precisão total)."""
    df = df.copy()
    for nome in VARIAVEIS.values():
        if prefixo + nome in df:
            df[prefixo + nome] = df[prefixo + nome].round(CASAS[nome] + extra)
    return df


# ------------------------------------------------------------------ 5. índices do ENOS
def indices():
    roni = pd.read_csv(INDICES / "RONI.ascii.txt", sep=r"\s+").rename(columns={"ANOM": "roni"})
    oni = pd.read_csv(INDICES / "ONI.ascii.txt", sep=r"\s+").rename(columns={"ANOM": "oni"})
    i = roni.merge(oni[["SEAS", "YR", "oni"]], on=["SEAS", "YR"])
    return i.rename(columns={"SEAS": "trimestre", "YR": "ano"})


# ------------------------------------------------------------------ metadados das estações
def estacoes(b):
    meta = (b.sort_values("data").groupby(["codigo", "evento"])
            [["estacao", "uf", "latitude", "longitude", "altitude"]].last().reset_index())

    linhas = []
    for cod, g in meta.groupby("codigo"):
        lat, lon, alt = g.latitude.to_numpy(), g.longitude.to_numpy(), g.altitude.to_numpy()
        d = max((distancia_km(lat[i], lon[i], lat[j], lon[j]) for i in range(len(g)) for j in range(len(g))), default=0)
        linhas.append(dict(codigo=cod, maior_distancia_km=round(float(d), 2),
                           maior_dif_altitude_m=round(float(alt.max() - alt.min()), 1)))
    dif = pd.DataFrame(linhas)
    meta = meta.merge(dif, on="codigo")
    meta["possivel_mudanca"] = (meta.maior_distancia_km > LIMITE_DIST_KM) | (meta.maior_dif_altitude_m > LIMITE_ALT_M)
    return meta


# ------------------------------------------------------------------ relatório
def tabela_md(df):
    cab = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    corpo = ["| " + " | ".join("" if pd.isna(v) else str(v) for v in linha) + " |" for linha in df.itertuples(index=False)]
    return "\n".join([cab, sep, *corpo])


def relatorio(m, n, base, est, marcados, pares):
    ordem = [6, 7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5]
    nomes = {6: "jun", 7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez",
             1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai"}

    def por_mes(df):
        t = df.groupby(["evento", "mes"]).size().unstack("mes").reindex(columns=ordem).fillna(0).astype(int)
        t.columns = [nomes[c] for c in t.columns]
        t["total"] = t.sum(axis=1)
        return t.reset_index()

    validos = por_mes(m[m.mes_valido])
    final = por_mes(base)
    est_ev = base.groupby("evento").codigo.nunique().rename("estacoes").reset_index()

    # motivos de exclusão dos meses dos eventos que não entram na normal (contraste e em estudo)
    def motivos_de(ev):
        e = m[m.evento == ev].merge(n[["codigo", "mes"]].assign(tem_normal=True), on=["codigo", "mes"], how="left")
        e["tem_normal"] = e.tem_normal.notna()
        return pd.DataFrame({
            "situação": ["entraram na base", f"mês inválido em {ev} (regra 3/5)",
                         "mês válido, mas a estação não tem normal para o mês", "inválido e sem normal"],
            "estação-mês": [int((e.mes_valido & e.tem_normal).sum()), int((~e.mes_valido & e.tem_normal).sum()),
                            int((e.mes_valido & ~e.tem_normal).sum()), int((~e.mes_valido & ~e.tem_normal).sum())],
        })

    falhas = pd.DataFrame({
        "variável": list(VARIAVEIS.values()),
        "meses válidos (todos os eventos)": [int(m[v].notna().sum()) for v in VARIAVEIS.values()],
        "meses inválidos": [int(m[v].isna().sum()) for v in VARIAVEIS.values()],
    })

    anom = [f"anom_{v}" for v in VARIAVEIS.values()]
    comum = base[base.comparavel_2026]
    medias = comum.groupby("evento")[anom].mean().round(2).reset_index()

    nome_est = est.drop_duplicates("codigo", keep="last").set_index("codigo").estacao
    if len(marcados):
        mk = (marcados.assign(estacao=marcados.codigo.map(nome_est))
              .groupby(["codigo", "estacao", "evento", "removido"])
              .agg(meses=("mes", lambda s: ", ".join(map(str, s))), desvio_mediano_hpa=("desvio_hpa", lambda s: round(s.median(), 3)),
                   pares=("pares", "max"))
              .reset_index().sort_values(["evento", "codigo"]))
    else:
        mk = pd.DataFrame()
    pares["grupo"] = np.where(pares.evento.isin(REFERENCIA), "referência", pares.evento)
    q = (pares.groupby("grupo").desvio_hpa.apply(lambda s: s.abs().quantile([0.5, 0.9, 0.99, 0.999]).round(2))
         .unstack().reset_index())
    q.columns = ["grupo", "mediana", "p90", "p99", "p99,9"]
    pares.drop(columns="grupo", inplace=True)

    texto = [
        "# Relatório da montagem da base (etapa 4)",
        "",
        "> Gerado automaticamente por `scripts/montagem_base.py`. Não editar à mão. Explicação em `docs/04_montagem_base/MONTAGEM_BASE.md`.",
        "",
        f"- Regra do mês válido: no máximo {MAX_FALTAS} dias sem medição no total e {MAX_FALTAS_SEGUIDAS} seguidos, em cada variável.",
        f"- Normal: média dos eventos {', '.join(REFERENCIA)}, exigindo o mês válido nos {len(REFERENCIA)}.",
        f"- Linhas na base final: **{len(base)}** · estações distintas: **{base.codigo.nunique()}**",
        "",
        "## Meses válidos por variável (todas as estações e eventos)",
        "",
        tabela_md(falhas),
        "",
        "## Estação-mês com as 5 variáveis válidas",
        "",
        tabela_md(validos),
        "",
        "## Base final (mês válido e com normal)",
        "",
        tabela_md(final),
        "",
        tabela_md(est_ev),
        "",
        f"## Meses de {EM_ESTUDO}: por que entraram ou não",
        "",
        tabela_md(motivos_de(EM_ESTUDO)),
        "",
        f"## Meses de {CONTRASTE} (La Niña): por que entraram ou não",
        "",
        tabela_md(motivos_de(CONTRASTE)),
        "",
        f"## Conferência: média das anomalias por evento (meses em que {EM_ESTUDO} tem dados)",
        "",
        "Só para conferir a montagem; não é resultado da análise. Nos 3 eventos de referência, a soma das médias tende a zero por construção.",
        "",
        tabela_md(medias),
        "",
        "## Conferência da pressão entre vizinhas",
        "",
        f"- Pares estação × vizinha (até {RAIO_PRESSAO_KM} km) avaliados mês a mês: **{len(pares)}**",
        f"- Limite: mediana dos desvios > {LIMITE_PRESSAO_HPA:g} hPa, com pelo menos {MIN_PARES} vizinhas; teste repetido até nenhuma estação passar do limite.",
        f"- Estação-mês marcados: **{len(marcados)}** ({int(marcados.mudou_de_lugar.sum()) if len(marcados) else 0} com mudança de lugar no cabeçalho)",
        "",
        "Desvio absoluto dos pares (hPa), antes de remover os marcados:",
        "",
        tabela_md(q),
        "",
        "Estação-mês marcados (lista completa em `pressao_marcados.csv`; todos os pares em `pressao_pares.csv`):",
        "",
        tabela_md(mk) if len(mk) else "Nenhum.",
        "",
    ]
    return "\n".join(texto)


def main():
    b = pd.read_csv(ENTRADA, parse_dates=["data"])
    est = estacoes(b)
    pares, marcados = conferencia_pressao(b, est)
    b = aplicar_conferencia(b, marcados)
    cal = calendario(b)
    m = mensal(cal)
    n = normais(m)

    # metadados: os do evento mais recente em que a estação aparece
    ultimo = est.sort_values("evento").drop_duplicates("codigo", keep="last")[
        ["codigo", "estacao", "uf", "latitude", "longitude", "altitude"]]
    m = m.merge(ultimo, on="codigo", how="left")
    m.insert(0, "classe", m.evento.map(CLASSE))
    m["trimestre"] = m.mes.map(lambda k: TRIMESTRES[k - 1])
    m = m.merge(indices(), on=["trimestre", "ano"], how="left")

    # 4. anomalias
    base = m[m.mes_valido].merge(n, on=["codigo", "mes"], how="inner")
    for nome in VARIAVEIS.values():
        base[f"anom_{nome}"] = (base[nome] - base[f"normal_{nome}"]).round(CASAS[nome])
    meses_estudo = set(base.loc[base.evento == EM_ESTUDO, "mes"])
    base["comparavel_2026"] = base.mes.isin(meses_estudo)

    ordem_ev = {ev: i for i, ev in enumerate(JANELAS)}
    base = base.sort_values(["evento", "ano", "mes", "codigo"], key=lambda s: s.map(ordem_ev) if s.name == "evento" else s)
    colunas = ["classe", "evento", "codigo", "estacao", "uf", "latitude", "longitude", "altitude",
               "ano", "mes", "trimestre", "roni", "oni", "comparavel_2026",
               *[f"anom_{v}" for v in VARIAVEIS.values()]]

    SAIDA.mkdir(parents=True, exist_ok=True)
    base[colunas].to_csv(SAIDA / "base_analise.csv", index=False)
    arredondar(m).sort_values(["evento", "codigo", "ano", "mes"]).to_csv(SAIDA / "mensal_completo.csv", index=False)
    arredondar(n, "normal_", extra=1).to_csv(SAIDA / "normais_referencia.csv", index=False)
    est.to_csv(SAIDA / "estacoes.csv", index=False)
    pares.to_csv(SAIDA / "pressao_pares.csv", index=False)
    marcados.to_csv(SAIDA / "pressao_marcados.csv", index=False)
    (SAIDA / "relatorio_montagem.md").write_text(relatorio(m, n, base, est, marcados, pares), encoding="utf-8")
    print(f"{len(m)} estação-mês | {int(m.mes_valido.sum())} válidos | {len(n)} normais | "
          f"{len(base)} linhas na base de análise -> {SAIDA}")


if __name__ == "__main__":
    main()
