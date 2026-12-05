"""Limpeza para o ReduzLab (etapa 5): base da etapa 4 -> arquivos de entrada para o ReduzLab.

Documentação completa: docs/05_limpeza_reduzlab/LIMPEZA_REDUZLAB.md

Por que este script existe:
  O ReduzLab usa como variável TODAS as colunas numéricas do arquivo, menos a coluna escolhida
  como rótulo. A base da etapa 4 (base_analise.csv) tem colunas numéricas que não podem entrar
  na redução (ano, RONI, ONI, latitude, longitude, altitude, mês). Por isso o arquivo de entrada
  precisa ter só o rótulo e as 5 anomalias.

O que faz:
  1. Lê a base final da etapa 4.
  2. Mantém só os meses em que 2026/27 tem dados (comparavel_2026 = True; em 05/12/2026, junho a novembro).
  3. Versão completa: todas as estações desses meses.
  4. Versão "mesmas estações": só as combinações estação + mês que existem em TODOS os eventos
     (os 3 de referência, a La Niña e 2026/27). Assim os eventos têm exatamente a mesma
     composição de lugares e meses.
  5. Grava cada versão com 6 colunas: classe + as 5 anomalias. Nenhum valor é alterado.

Uso:
    python scripts/limpeza_reduzlab.py

Lê    <ENOS>/dados_processados/montagem_base/base_analise.csv
Grava em <ENOS>/dados_processados/limpeza_reduzlab:
    entrada_reduzlab.csv                   versão completa
    entrada_reduzlab_mesmas_estacoes.csv   versão com as estações e meses presentes em todos os eventos

As linhas ficam na mesma ordem da base_analise.csv. Para saber de que estação e mês é cada
ponto, basta aplicar os mesmos filtros na base_analise.csv (a função selecionar faz isso).
"""
from pathlib import Path

import pandas as pd

ENOS = Path(__file__).resolve().parents[1]
ENTRADA = ENOS / "dados_processados" / "montagem_base" / "base_analise.csv"
SAIDA = ENOS / "dados_processados" / "limpeza_reduzlab"

ROTULO = "classe"
VARIAVEIS = ["anom_chuva_mm_dia", "anom_tmax_c", "anom_tmin_c", "anom_ur_pct", "anom_pressao_hpa"]
EM_ESTUDO = "2026/27"


def selecionar(base):
    """Devolve as duas versões, ainda com todas as colunas (para conferência e identificação)."""
    comparavel = base[base["comparavel_2026"]]

    # Combinações estação + mês presentes em todos os eventos (na prática, as de 2026/27 que também
    # existem na La Niña; os 3 eventos de referência sempre têm as mesmas por causa da normal).
    eventos_por_par = comparavel.groupby(["codigo", "mes"])["evento"].transform("nunique")
    mesmas = comparavel[eventos_por_par == comparavel["evento"].nunique()]

    return {"entrada_reduzlab.csv": comparavel, "entrada_reduzlab_mesmas_estacoes.csv": mesmas}


def conferir(nome, df):
    """Conferências que precisam valer em qualquer rodada; param o script se falharem."""
    assert df[VARIAVEIS].notna().all().all(), f"{nome}: há anomalia vazia"
    assert not df.duplicated(["evento", "codigo", "ano", "mes"]).any(), f"{nome}: linha repetida"
    if nome == "entrada_reduzlab_mesmas_estacoes.csv":
        # Cada estação + mês tem que aparecer exatamente uma vez em cada um dos eventos (hoje, 5).
        por_par = df.groupby(["codigo", "mes"])["evento"].nunique()
        assert (por_par == df["evento"].nunique()).all(), f"{nome}: composição diferente entre eventos"


def main():
    base = pd.read_csv(ENTRADA)
    SAIDA.mkdir(parents=True, exist_ok=True)

    for nome, df in selecionar(base).items():
        conferir(nome, df)
        df[[ROTULO] + VARIAVEIS].to_csv(SAIDA / nome, index=False)

        print(f"\n{nome}: {len(df)} linhas, {df['codigo'].nunique()} estações")
        print("  linhas por classe:", df[ROTULO].value_counts().to_dict())
        print("  estações por UF:", df.drop_duplicates("codigo")["uf"].value_counts().to_dict())
        print("  linhas por mês:", df.groupby("mes").size().to_dict())


if __name__ == "__main__":
    main()
