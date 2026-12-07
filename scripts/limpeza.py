"""Etapa 3 — Limpeza: dados horários do INMET -> base diária confiável.

Documentação completa: docs/03_limpeza/LIMPEZA.md

O que faz:
  1. Lê os arquivos de dados_brutos/ (dois formatos do INMET; vazio e -9999 = ausente).
  2. Controle de qualidade de cada valor horário (regras R1 a R8). Valor reprovado vira ausente;
     NADA é preenchido ou inventado. Cada valor removido é registrado com a regra que o removeu.
  3. Monta os dias em horário local (UTC-3), com regra de completude.
  4. Confere a coerência diária (Tmáx >= Tmín).
  5. Recorta a janela de cada evento (junho -> maio).

Uso (de qualquer pasta):
    python scripts/limpeza.py

Lê <ENOS>/dados_brutos e grava em <ENOS>/dados_processados/limpeza:
    base_diaria_limpa.csv                  uma linha por estação x dia (janela de cada evento)
    valores_removidos.csv                  cada valor horário ou diário removido e a regra
    chuva_sequencias_zero_avaliadas.csv    toda sequência longa de chuva zero e a comparação com as vizinhas (R7)
    chuva_meses_avaliados.csv              meses com dias de chuva generalizada em que a estação ficou seca (R8)
    relatorio_limpeza.md                   contagens geradas automaticamente
"""
from pathlib import Path

import numpy as np
import pandas as pd

ENOS = Path(__file__).resolve().parents[1]
BRUTOS = ENOS / "dados_brutos"
SAIDA = ENOS / "dados_processados" / "limpeza"

# Pasta -> (rótulo do evento, primeiro dia da janela, último dia da janela) em horário local
EVENTOS = {
    "la_nina": ("2010/11", "2010-06-01", "2011-05-31"),   # contraste (etapa 1, seção 6.6)
    "neutro": ("2013/14", "2013-06-01", "2014-05-31"),
    "forte": ("2015/16", "2015-06-01", "2016-05-31"),
    "fraco": ("2018/19", "2018-06-01", "2019-05-31"),
    "2026": ("2026/27", "2026-06-01", "2027-05-31"),
}
# Colunas do arquivo horário do INMET (posição a partir de 0)
COLUNAS = {2: "precip", 3: "pressao", 7: "temp", 9: "tmax", 10: "tmin", 15: "ur"}
VARIAVEIS = ["precip", "pressao", "tmax", "tmin", "ur"]   # as 5 do estudo ("temp" é só auxiliar)
FUSO = pd.Timedelta(hours=3)                              # horário local = UTC - 3

# ---- parâmetros das regras (justificativa em docs/03_limpeza/LIMPEZA.md) ----
FAIXA = {"temp": (-80, 60), "tmax": (-80, 60), "tmin": (-80, 60), "ur": (0, 100), "pressao": (500, 1100), "precip": (0, None)}
PICO = {"tmax": (10.0, 3.0), "tmin": (10.0, 3.0), "pressao": (10.0, 2.0)}   # (afastamento mínimo, concordância das bordas)
PICO_MAX_HORAS = 3
ZERO_BORDA = 5.0                       # zero falso: bordas a mais de 5 °C de 0, mesmo sinal
CONGELA_HORAS = 6                      # temp, pressão e umidade paradas juntas
REPETE = {"tmax": 12, "tmin": 12, "pressao": 12}
REPETE_UR_HORAS, REPETE_UR_LIMITE = 24, 95
CHUVA_ZERO_HORAS = 15 * 24
CHUVA_RAIO_KM, CHUVA_VIZ_COBERTURA, CHUVA_VIZ_MM = 75, 0.90, 50.0
R8_DIA_MM, R8_SECO_MM, R8_MIN_DIAS = 10.0, 1.0, 3   # dia de chuva generalizada; estação seca; dias no mês
MAX_RODADAS_CHUVA = 20
MIN_HORAS_DIA = 20                     # tmax, tmin, pressão e umidade
MIN_HORAS_DIA_CHUVA = 24


# ------------------------------------------------------------------ leitura
def ler_arquivo(p):
    linhas = p.read_text(encoding="latin-1").splitlines()
    # metadados pela posição da linha (o rótulo muda entre formatos: "ESTAÇÃO" / "ESTACAO")
    meta = [l.split(";")[1].strip() for l in linhas[:8]]   # região, UF, estação, código, lat, lon, alt, fundação
    df = pd.DataFrame([l.split(";") for l in linhas[9:] if l.strip()])
    out = pd.DataFrame(index=df.index)
    out["codigo"] = meta[3]
    out["estacao"] = meta[2]
    out["uf"] = meta[1]
    out["latitude"] = float(meta[4].replace(",", "."))
    out["longitude"] = float(meta[5].replace(",", "."))
    out["altitude"] = float(meta[6].replace(",", "."))
    out["pasta"] = p.relative_to(BRUTOS).parts[0]
    hora = df[1].str.extract(r"(\d{2})")[0].astype(int)
    out["ts_utc"] = pd.to_datetime(df[0].str.replace("/", "-"), format="%Y-%m-%d") + pd.to_timedelta(hora, unit="h")
    for i, nome in COLUNAS.items():
        v = pd.to_numeric(df[i].str.strip().str.replace(",", "."), errors="coerce")   # vazio -> NaN
        out[nome] = v.mask(v == -9999)                                                # -9999 -> NaN
    return out


def ler_todos():
    arquivos = [p for p in sorted(BRUTOS.rglob("*.CSV")) if p.relative_to(BRUTOS).parts[0] in EVENTOS]
    h = pd.concat([ler_arquivo(p) for p in arquivos], ignore_index=True)
    return h.sort_values(["codigo", "ts_utc"]).reset_index(drop=True), len(arquivos)


# ------------------------------------------------------------------ utilidades de série
def contiguo(h):
    """True quando a linha é a hora seguinte da mesma estação."""
    return ((h.codigo == h.codigo.shift()) & (h.ts_utc - h.ts_utc.shift() == pd.Timedelta(hours=1))).to_numpy()


def comprimento_sequencia(s, cont):
    """Para cada hora, o tamanho da sequência de valores idênticos (não ausentes) a que ela pertence."""
    novo = (s != s.shift()).to_numpy() | ~cont | s.isna().to_numpy()
    grupo = np.cumsum(novo)
    tam = pd.Series(grupo).map(pd.Series(grupo).value_counts()).to_numpy()
    return np.where(s.notna().to_numpy(), tam, 0)


def excursoes(s, cont, afast, concord, max_h):
    """Blocos de 1..max_h horas que se afastam > afast das duas bordas (mesmo sentido),
    com as bordas concordando entre si (< concord). Retorna máscara das horas do bloco."""
    x = s.to_numpy(dtype=float)
    n = len(x)
    marca = np.zeros(n, dtype=bool)
    c = np.asarray(cont)
    for k in range(1, max_h + 1):
        idx = np.arange(1, n - k)                       # bloco = idx .. idx+k-1; bordas idx-1 e idx+k
        ok = np.ones(len(idx), dtype=bool)
        for j in range(k + 1):                          # contiguidade de idx-1 até idx+k
            ok &= c[idx + j]
        esq, dir_ = x[idx - 1], x[idx + k]
        ok &= ~np.isnan(esq) & ~np.isnan(dir_) & (np.abs(esq - dir_) < concord)
        acima = ok.copy()
        abaixo = ok.copy()
        for j in range(k):
            v = x[idx + j]
            acima &= ~np.isnan(v) & (v - esq > afast) & (v - dir_ > afast)
            abaixo &= ~np.isnan(v) & (esq - v > afast) & (dir_ - v > afast)
        for j in range(k):
            marca[idx[acima | abaixo] + j] = True
    return marca


def zeros_falsos(s, cont, borda, max_h):
    """Blocos de 1..max_h horas com valor exatamente 0,0 cujas duas bordas estão a mais de `borda` de zero, com o mesmo sinal."""
    x = s.to_numpy(dtype=float)
    n = len(x)
    marca = np.zeros(n, dtype=bool)
    c = np.asarray(cont)
    for k in range(1, max_h + 1):
        idx = np.arange(1, n - k)
        ok = np.ones(len(idx), dtype=bool)
        for j in range(k + 1):
            ok &= c[idx + j]
        for j in range(k):
            ok &= x[idx + j] == 0
        esq, dir_ = x[idx - 1], x[idx + k]
        ok &= ((esq > borda) & (dir_ > borda)) | ((esq < -borda) & (dir_ < -borda))
        for j in range(k):
            marca[idx[ok] + j] = True
    return marca


def distancia_km(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


# ------------------------------------------------------------------ controle de qualidade horário
def controle_horario(h):
    cont = contiguo(h)
    removidos = []
    regras_aplicadas = []

    def remover(mascara, variavel, regra):
        m = np.asarray(mascara) & h[variavel].notna().to_numpy()
        if m.any():
            r = h.loc[m, ["codigo", "estacao", "pasta", "ts_utc"]].copy()
            r["variavel"], r["valor"], r["regra"] = variavel, h.loc[m, variavel].to_numpy(), regra
            removidos.append(r)
            h.loc[m, variavel] = np.nan
        regras_aplicadas.append((regra, variavel, int(m.sum())))

    # R1 faixa física
    for v, (lo, hi) in FAIXA.items():
        m = h[v] < lo if lo is not None else np.zeros(len(h), bool)
        if hi is not None:
            m = m | (h[v] > hi)
        remover(m, v, "R1 faixa física")

    # R2 coerência na mesma hora: Tmín > Tmáx
    m = (h.tmin > h.tmax).to_numpy()
    remover(m, "tmax", "R2 Tmín > Tmáx na mesma hora")
    remover(m, "tmin", "R2 Tmín > Tmáx na mesma hora")

    # R3 picos de 1 a 3 horas que vão e voltam
    for v, (afast, concord) in PICO.items():
        remover(excursoes(h[v], cont, afast, concord, PICO_MAX_HORAS), v, "R3 pico isolado")

    # R4 zero falso de temperatura
    for v in ("tmax", "tmin"):
        remover(zeros_falsos(h[v], cont, ZERO_BORDA, PICO_MAX_HORAS), v, "R4 zero falso")

    # R5 congelamento simultâneo de temperatura, pressão e umidade
    congelado = ((comprimento_sequencia(h.temp, cont) >= CONGELA_HORAS)
                 & (comprimento_sequencia(h.pressao, cont) >= CONGELA_HORAS)
                 & (comprimento_sequencia(h.ur, cont) >= CONGELA_HORAS))
    for v in ("tmax", "tmin", "pressao", "ur"):
        remover(congelado, v, "R5 congelamento simultâneo")

    # R6 valor repetido por tempo demais (uma variável)
    for v, horas in REPETE.items():
        remover(comprimento_sequencia(h[v], cont) >= horas, v, "R6 valor repetido")
    m = (comprimento_sequencia(h.ur, cont) >= REPETE_UR_HORAS) & (h.ur < REPETE_UR_LIMITE).to_numpy()
    remover(m, "ur", "R6 valor repetido")

    # R7 pluviômetro parado e R8 pluviômetro que não registra a chuva das vizinhas.
    # As duas comparam a estação com as vizinhas; uma vizinha cujos dados uma das duas regras remove
    # não pode servir de comparação. Por isso as duas são recalculadas, sem esses trechos, até nada mudar.
    est = h.drop_duplicates("codigo").set_index("codigo")[["latitude", "longitude"]]
    vizinhas = {}
    for c in est.index:
        d = distancia_km(est.at[c, "latitude"], est.at[c, "longitude"], est.latitude, est.longitude)
        vizinhas[c] = list(d[(d <= CHUVA_RAIO_KM) & (d.index != c)].index)
    seq, grupo = sequencias_zero(h, cont)
    m7 = np.zeros(len(h), dtype=bool)
    m8 = np.zeros(len(h), dtype=bool)
    for _ in range(MAX_RODADAS_CHUVA):
        filtrada = h.precip.mask(m7 | m8)          # o que as vizinhas podem oferecer de comparação
        chuva = h.assign(precip=filtrada).pivot_table(index="ts_utc", columns="codigo", values="precip", aggfunc="first")
        avaliadas, novo7 = avaliar_r7(seq, grupo, chuva, vizinhas)
        meses, novo8 = avaliar_r8(h, h.precip.mask(novo7), filtrada, vizinhas)
        if (novo7 == m7).all() and (novo8 == m8).all():
            break
        m7, m8 = novo7, novo8
    else:
        raise RuntimeError("R7/R8 não estabilizaram")
    remover(m7, "precip", "R7 pluviômetro parado")
    remover(m8, "precip", "R8 chuva das vizinhas não registrada")

    rem = pd.concat(removidos, ignore_index=True) if removidos else pd.DataFrame()
    return (h, rem, pd.DataFrame(regras_aplicadas, columns=["regra", "variavel", "removidos"]),
            avaliadas, meses)


def sequencias_zero(h, cont):
    """Sequências de chuva 0,0 contínua com pelo menos CHUVA_ZERO_HORAS horas (candidatas da R7)."""
    s = h.precip
    novo = (s != s.shift()).to_numpy() | ~cont | s.isna().to_numpy()
    grupo = np.cumsum(novo)
    seq = h.assign(g=grupo).groupby("g").agg(codigo=("codigo", "first"), estacao=("estacao", "first"),
                                             ini=("ts_utc", "first"), fim=("ts_utc", "last"),
                                             horas=("ts_utc", "size"), valor=("precip", "first"))
    return seq[(seq.valor == 0) & (seq.horas >= CHUVA_ZERO_HORAS)], grupo


def avaliar_r7(seq, grupo, chuva, vizinhas):
    """R7: a sequência de zeros é removida quando TODAS as vizinhas com dados registram chuva no período."""
    avaliadas = []
    m7 = np.zeros(len(grupo), dtype=bool)
    for g, x in seq.iterrows():
        totais = {}
        for c in vizinhas[x.codigo]:
            if c not in chuva.columns:
                continue
            trecho = chuva.loc[x.ini:x.fim, c]
            if trecho.notna().mean() >= CHUVA_VIZ_COBERTURA:
                totais[c] = round(float(trecho.sum()), 1)
        quebrado = len(totais) >= 1 and min(totais.values()) >= CHUVA_VIZ_MM
        avaliadas.append(dict(codigo=x.codigo, estacao=x.estacao, inicio_utc=x.ini, fim_utc=x.fim,
                              dias=round(x.horas / 24, 1), vizinhas_com_dados=len(totais),
                              chuva_vizinhas_mm="; ".join(f"{k}={v}" for k, v in sorted(totais.items())),
                              menor_chuva_vizinha_mm=min(totais.values()) if totais else np.nan,
                              decisao="removida (pluviômetro parado)" if quebrado else "mantida"))
        if quebrado:
            m7 |= grupo == g
    return pd.DataFrame(avaliadas), m7


def avaliar_r8(h, precip_estacao, precip_vizinhas, vizinhas):
    """R8: no mês, dias de chuva generalizada (todas as vizinhas com dia completo e >= R8_DIA_MM) em que a
    estação ficou seca (< R8_SECO_MM). Com pelo menos R8_MIN_DIAS desses dias, a estação seca em TODOS eles
    e a menor chuva entre as vizinhas, dia a dia, somando >= CHUVA_VIZ_MM nesses dias, a chuva da estação
    no mês inteiro é removida.
    A estação avaliada usa os próprios dados (sem a R8); as vizinhas, os dados já filtrados por R7 e R8."""
    dia_local = (h.ts_utc - FUSO - pd.Timedelta(hours=1)).dt.floor("D")       # chuva: hora que termina no registro

    def diaria(p):
        soma = pd.DataFrame({"codigo": h.codigo, "dia": dia_local, "p": p}).groupby(["codigo", "dia"]).p.agg(["sum", "count"])
        return soma["sum"].where(soma["count"] == 24).unstack("codigo")       # só dias completos

    dia, dia_viz = diaria(precip_estacao), diaria(precip_vizinhas)
    linhas, marcar = [], []
    for c in dia.columns:
        viz = [v for v in vizinhas[c] if v in dia_viz.columns]
        if not viz:
            continue
        nb = dia_viz[viz].reindex(dia.index)
        menor = nb.min(axis=1).where(nb.notna().any(axis=1))
        ok = dia[c].notna() & (menor >= R8_DIA_MM)
        if not ok.any():
            continue
        t = pd.DataFrame({"est": dia.loc[ok, c], "viz": menor[ok]})
        for mes, y in t.groupby(t.index.to_period("M")):
            secos = int((y.est < R8_SECO_MM).sum())
            if len(y) < R8_MIN_DIAS or secos == 0:
                continue
            remove = secos == len(y) and y.viz.sum() >= CHUVA_VIZ_MM
            linhas.append(dict(codigo=c, mes=str(mes), dias_chuva_generalizada=len(y), dias_secos_na_estacao=secos,
                               chuva_estacao_nesses_dias_mm=round(float(y.est.sum()), 1),
                               menor_chuva_vizinhas_nesses_dias_mm=round(float(y.viz.sum()), 1),
                               decisao="removida (chuva das vizinhas não registrada)" if remove else "mantida"))
            if remove:
                marcar.append((c, mes))
    m8 = np.zeros(len(h), dtype=bool)
    if marcar:
        alvo = pd.MultiIndex.from_tuples([(c, m.start_time) for c, m in marcar])
        chave = pd.MultiIndex.from_arrays([h.codigo, dia_local.dt.to_period("M").dt.start_time])
        m8 = chave.isin(alvo)
    meses = pd.DataFrame(linhas, columns=["codigo", "mes", "dias_chuva_generalizada", "dias_secos_na_estacao",
                                          "chuva_estacao_nesses_dias_mm", "menor_chuva_vizinhas_nesses_dias_mm", "decisao"])
    return meses, np.asarray(m8)


# ------------------------------------------------------------------ agregação diária
def agregar_dias(h):
    # Instantâneas (pressão, umidade): leitura na hora H -> dia local de H - 3 h.
    # Acumuladas na hora anterior (chuva, Tmáx, Tmín): o valor de H cobre [H-1, H) -> dia local de H - 1 h - 3 h.
    # Assim o dia local (00h-24h) usa as leituras 03 UTC..02 UTC e as acumulações que terminam 04 UTC..03 UTC.
    h["data"] = (h.ts_utc - FUSO).dt.floor("D")
    h["data_acum"] = (h.ts_utc - FUSO - pd.Timedelta(hours=1)).dt.floor("D")
    inst = h.groupby(["codigo", "data"]).agg(
        estacao=("estacao", "first"), uf=("uf", "first"), latitude=("latitude", "first"),
        longitude=("longitude", "first"), altitude=("altitude", "first"),
        ur_pct=("ur", "mean"), pressao_hpa=("pressao", "mean"),
        n_ur=("ur", "count"), n_pressao=("pressao", "count"))
    acum = h.groupby(["codigo", "data_acum"]).agg(
        precip_mm=("precip", "sum"), tmax_c=("tmax", "max"), tmin_c=("tmin", "min"),
        n_precip=("precip", "count"), n_tmax=("tmax", "count"), n_tmin=("tmin", "count"))
    acum.index = acum.index.set_names(["codigo", "data"])
    d = inst.join(acum, how="inner").reset_index()
    d["precip_mm"] = d.precip_mm.where(d.n_precip >= MIN_HORAS_DIA_CHUVA)
    for v, n in (("tmax_c", "n_tmax"), ("tmin_c", "n_tmin"), ("ur_pct", "n_ur"), ("pressao_hpa", "n_pressao")):
        d[v] = d[v].where(d[n] >= MIN_HORAS_DIA)
    d["ur_pct"] = d.ur_pct.round(1)
    d["pressao_hpa"] = d.pressao_hpa.round(1)
    d["precip_mm"] = d.precip_mm.round(1)
    # coerência diária: Tmáx < Tmín no mesmo dia
    inc = d.tmax_c < d.tmin_c
    rem = d.loc[inc, ["codigo", "estacao", "data", "tmax_c", "tmin_c"]].copy()
    d.loc[inc, ["tmax_c", "tmin_c"]] = np.nan
    return d, rem


def recortar_janelas(d, h):
    pasta_da_estacao_dia = h.assign(data=(h.ts_utc - FUSO).dt.floor("D")).groupby(["codigo", "data"]).pasta.first()
    d = d.join(pasta_da_estacao_dia, on=["codigo", "data"])
    partes = []
    for pasta, (rotulo, ini, fim) in EVENTOS.items():
        x = d[(d.pasta == pasta) & (d.data >= ini) & (d.data <= fim)].copy()
        x.insert(0, "evento", rotulo)
        x.insert(0, "classe", {"2026": "em estudo", "la_nina": "la nina"}.get(pasta, pasta))
        partes.append(x)
    out = pd.concat(partes, ignore_index=True).drop(columns="pasta")
    return out.sort_values(["evento", "codigo", "data"]).reset_index(drop=True)


# ------------------------------------------------------------------ relatório
def tabela_md(df):
    cab = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    corpo = ["| " + " | ".join("" if pd.isna(v) else str(v) for v in linha) + " |" for linha in df.itertuples(index=False)]
    return "\n".join([cab, sep, *corpo])


def relatorio(n_arquivos, validos_antes, regras, rem_h, rem_d, avaliadas, meses, base):
    validos = pd.Series(validos_antes)
    por_regra = regras.pivot_table(index="regra", columns="variavel", values="removidos", aggfunc="sum").fillna(0).astype(int)
    por_regra = por_regra.reindex(columns=[v for v in VARIAVEIS + ["temp"] if v in por_regra.columns])
    por_regra = por_regra.drop(columns=[c for c in ["temp"] if c in por_regra.columns])
    total = por_regra.sum()
    pct = (100 * total / validos[total.index]).round(3)
    resumo = pd.DataFrame({"variável": total.index, "valores horários válidos (antes)": validos[total.index].values,
                           "removidos": total.values, "% removido": pct.values})
    dias = base.groupby("evento").agg(estacoes=("codigo", "nunique"), dias_estacao=("data", "size"),
                                      precip=("precip_mm", "count"), tmax=("tmax_c", "count"), tmin=("tmin_c", "count"),
                                      ur=("ur_pct", "count"), pressao=("pressao_hpa", "count")).reset_index()
    texto = [
        "# Relatório da limpeza (etapa 3)",
        "",
        "> Gerado automaticamente por `scripts/limpeza.py`. Não editar à mão. Explicação em `docs/03_limpeza/LIMPEZA.md`.",
        "",
        f"- Arquivos lidos: **{n_arquivos}**",
        f"- Valores horários removidos: **{len(rem_h)}** · valores diários removidos (coerência diária): **{2 * len(rem_d)}**",
        "",
        "## Valores horários removidos por variável",
        "",
        tabela_md(resumo),
        "",
        "## Valores horários removidos por regra",
        "",
        tabela_md(por_regra.reset_index()),
        "",
        "## Valores horários removidos por regra e pasta",
        "",
        tabela_md(rem_h.pivot_table(index="regra", columns="pasta", values="valor", aggfunc="size")
                  .reindex(columns=list(EVENTOS)).fillna(0).astype(int).reset_index()),
        "",
        "## Sequências longas de chuva zero (R7)",
        "",
        f"- Avaliadas (≥ {CHUVA_ZERO_HORAS // 24} dias seguidos com 0,0 mm): **{len(avaliadas)}**",
        f"- Removidas (todas as vizinhas a até {CHUVA_RAIO_KM} km com ≥ {CHUVA_VIZ_MM:.0f} mm no período): "
        f"**{int((avaliadas.decisao != 'mantida').sum()) if len(avaliadas) else 0}**",
        f"- Mantidas: **{int((avaliadas.decisao == 'mantida').sum()) if len(avaliadas) else 0}** (seca real ou sem vizinhas para comparar)",
        "",
        "Lista completa: `chuva_sequencias_zero_avaliadas.csv`.",
        "",
        "## Meses sem a chuva das vizinhas (R8)",
        "",
        f"- Avaliados (≥ {R8_MIN_DIAS} dias com ≥ {R8_DIA_MM:.0f} mm em todas as vizinhas a até {CHUVA_RAIO_KM} km "
        f"e a estação com < {R8_SECO_MM:.0f} mm em pelo menos um deles): **{len(meses)}**",
        f"- Removidos (estação com < {R8_SECO_MM:.0f} mm em todos esses dias, com a menor chuva das vizinhas, dia a dia, somando ≥ {CHUVA_VIZ_MM:.0f} mm): "
        f"**{int((meses.decisao != 'mantida').sum())}**",
        "",
        tabela_md(meses[meses.decisao != "mantida"]) if (meses.decisao != "mantida").any() else "",
        "",
        "Lista completa: `chuva_meses_avaliados.csv`.",
        "",
        "## Coerência diária",
        "",
        f"Dias com Tmáx < Tmín (os dois valores removidos): **{len(rem_d)}**",
        "",
        "## Base diária final (janela de cada evento)",
        "",
        "Dias-estação com valor válido em cada variável:",
        "",
        tabela_md(dias),
        "",
    ]
    return "\n".join(texto)


def main():
    h, n_arquivos = ler_todos()
    validos_antes = {v: int(h[v].notna().sum()) for v in VARIAVEIS}
    h, rem_h, regras, avaliadas, meses = controle_horario(h)
    d, rem_d = agregar_dias(h)
    base = recortar_janelas(d, h)

    SAIDA.mkdir(parents=True, exist_ok=True)
    colunas = ["classe", "evento", "codigo", "estacao", "uf", "latitude", "longitude", "altitude", "data",
               "precip_mm", "tmax_c", "tmin_c", "ur_pct", "pressao_hpa",
               "n_precip", "n_tmax", "n_tmin", "n_ur", "n_pressao"]
    base[colunas].to_csv(SAIDA / "base_diaria_limpa.csv", index=False, date_format="%Y-%m-%d")

    rem_d_long = pd.concat([
        rem_d.assign(variavel="tmax_c", valor=rem_d.tmax_c),
        rem_d.assign(variavel="tmin_c", valor=rem_d.tmin_c),
    ])[["codigo", "estacao", "data", "variavel", "valor"]].assign(regra="D1 Tmáx < Tmín no dia")
    rem_h_out = rem_h.rename(columns={"ts_utc": "data_hora_utc"})
    pd.concat([rem_h_out, rem_d_long.rename(columns={"data": "data_local"})], ignore_index=True).to_csv(
        SAIDA / "valores_removidos.csv", index=False)
    avaliadas.to_csv(SAIDA / "chuva_sequencias_zero_avaliadas.csv", index=False)
    meses.to_csv(SAIDA / "chuva_meses_avaliados.csv", index=False)
    (SAIDA / "relatorio_limpeza.md").write_text(
        relatorio(n_arquivos, validos_antes, regras, rem_h, rem_d, avaliadas, meses, base), encoding="utf-8")
    print(f"{n_arquivos} arquivos | {len(rem_h)} valores horários removidos | {len(base)} linhas na base diária -> {SAIDA}")


if __name__ == "__main__":
    main()
