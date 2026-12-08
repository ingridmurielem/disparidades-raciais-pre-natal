"""Exporta os agrupamentos do K-médias para o Tableau.

Mesma preparação e o mesmo k do notebook 04_7_kmeans: idade da mãe,
consultas, semanas e peso. Cesárea, baixo peso, raça/cor e setor do
hospital só entram na leitura. O setor não entra na distância.
"""

import os
from pathlib import Path

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "8")

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / "planilhas" / "sinasc_poa_2018_2022_limpo.csv"
CNES_ORIGEM = RAIZ / "cnes" / "estabelecimentos_parto_poa.csv"
DESTINO = Path(__file__).resolve().parent / "sinasc_poa_agrupamentos.csv"
DESTINO_XLSX = Path(__file__).resolve().parent / "sinasc_poa_agrupamentos.xlsx"

ATRIBUTOS = ["IDADEMAE", "CONSPRENAT", "SEMAGESTAC", "PESO"]
NOMES = {
    0: "Menor idade gestacional",
    1: "Termo, mãe mais jovem",
    2: "Termo, mais consultas",
}


def periodo(ano):
    if ano <= 2019:
        return "Pré-pandemia (2018–2019)"
    if ano <= 2021:
        return "Emergência (2020–2021)"
    return "2022 (fim da ESPIN)"


def raca(codigo):
    if codigo == 1:
        return "Branca"
    if codigo in (2, 4):
        return "Negra"
    return "Outra"


def via(codigo):
    if codigo == 1:
        return "Vaginal"
    if codigo == 2:
        return "Cesárea"
    return "Sem informação"


def texto_codigo(valor) -> str:
    if pd.isna(valor):
        return ""
    texto = str(valor).strip()
    if texto.endswith(".0"):
        texto = texto[:-2]
    return texto


def setor_hospital(base: pd.DataFrame) -> pd.DataFrame:
    """Setor só para parto em hospital de Porto Alegre com ficha no CNES."""
    cnes = pd.read_csv(CNES_ORIGEM, sep=";", dtype=str)
    cnes["CNES"] = cnes["CNES"].map(texto_codigo).map(lambda c: c.zfill(7) if c else "")
    base = base.copy()
    base["CNES"] = base["CODESTAB"].map(texto_codigo).map(lambda c: c.zfill(7) if c else "")
    base = base.merge(
        cnes[["CNES", "Estabelecimento", "Tipo", "Setor"]],
        on="CNES",
        how="left",
    )
    em_poa = base["CODMUNNASC"].map(texto_codigo).eq("431490")
    tipo = base["Tipo"].fillna("")
    hospital = tipo.str.contains("HOSPITAL") & ~tipo.str.contains("PRE-HOSPITALAR")
    com_setor = em_poa & hospital & base["Setor"].notna()
    base["Setor leitura"] = pd.NA
    base["Estabelecimento leitura"] = pd.NA
    base.loc[com_setor, "Estabelecimento leitura"] = base.loc[com_setor, "Estabelecimento"]
    base.loc[com_setor & base["Setor"].eq("Público"), "Setor leitura"] = "Público"
    base.loc[
        com_setor & base["Setor"].eq("Privado sem fins lucrativos"),
        "Setor leitura",
    ] = "Particular"
    return base


def main():
    df = pd.read_csv(ORIGEM, sep=";", low_memory=False)
    base = df.loc[
        df["IDADEMAE"].ne(99),
        ATRIBUTOS + ["ANO", "PARTO", "RACACORMAE", "BAIXO_PESO", "NEGRA", "CODESTAB", "CODMUNNASC"],
    ].dropna(subset=ATRIBUTOS).copy()
    base = setor_hospital(base)

    X = StandardScaler().fit_transform(base[ATRIBUTOS].to_numpy(dtype=float))
    ks = np.arange(1, 11)
    inercias = np.array(
        [KMeans(n_clusters=int(k), n_init=10, random_state=42).fit(X).inertia_ for k in ks]
    )
    quedas = inercias[:-1] - inercias[1:]
    k = int(np.argmin(quedas[1:] / quedas[:-1]) + 2)

    bruto = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X)
    base["grupo_bruto"] = bruto
    medias = base.groupby("grupo_bruto")[["SEMAGESTAC", "IDADEMAE"]].mean()
    prematuro = medias["SEMAGESTAC"].idxmin()
    resto = medias.drop(index=prematuro)
    jovem = resto["IDADEMAE"].idxmin()
    mais_consultas = resto.index.difference([jovem])[0]
    mapa = {prematuro: 0, jovem: 1, mais_consultas: 2}

    saida = pd.DataFrame(
        {
            "Grupo": base["grupo_bruto"].map(mapa).map(NOMES),
            "Ano": base["ANO"].astype(int),
            "Período": base["ANO"].map(periodo),
            "Idade da mãe": base["IDADEMAE"].astype(float),
            "Consultas de pré-natal": base["CONSPRENAT"].astype(float),
            "Semanas de gestação": base["SEMAGESTAC"].astype(float),
            "Peso ao nascer (g)": base["PESO"].astype(float),
            "Via de parto": base["PARTO"].map(via),
            "Baixo peso": np.where(base["BAIXO_PESO"].eq(1), "Sim", "Não"),
            "Raça/cor": base["RACACORMAE"].map(raca),
            "Setor": base["Setor leitura"],
            "Estabelecimento": base["Estabelecimento leitura"],
        }
    )
    saida.to_csv(DESTINO, index=False, encoding="utf-8-sig")
    saida.to_excel(DESTINO_XLSX, index=False, sheet_name="Agrupamentos")
    print(f"k = {k}")
    print(f"{len(saida):,} linhas em {DESTINO}")
    print(saida.groupby("Grupo").size().to_string())
    print(saida["Setor"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
