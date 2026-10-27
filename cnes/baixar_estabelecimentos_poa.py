"""Baixa o CNES dos estabelecimentos com parto em Porto Alegre.

Cruza o CODESTAB do SINASC (nascimentos com CODMUNNASC = 431490) com a
ficha atual do CNES. A natureza jurídica vem do CNPJ na BrasilAPI.
Gestão municipal no CNES não significa hospital público: ela indica o
gestor do convênio SUS.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / "planilhas" / "sinasc_poa_2018_2022_limpo.csv"
DESTINO = Path(__file__).resolve().parent / "estabelecimentos_parto_poa.csv"
MUNICIPIO = "431490"
FICHA = "https://cnes2.datasus.gov.br/Exibe_Ficha_Estabelecimento.asp?VCo_Unidade={unidade}"
BASICO = "https://cnes2.datasus.gov.br/Mod_Basico.asp?VCo_Unidade={unidade}"
CNPJ_API = "https://brasilapi.com.br/api/cnpj/v1/{cnpj}"


def obter(url: str) -> str:
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=40) as resposta:
        bruto = resposta.read()
    if url.startswith("https://brasilapi.com.br"):
        return bruto.decode("utf-8")
    return bruto.decode("latin-1", errors="replace")


def linhas(html: str) -> list[list[str]]:
    saida = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.I | re.S):
        celulas = []
        for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.I | re.S):
            texto = re.sub(r"<[^>]+>", " ", td)
            texto = texto.replace("&nbsp;", " ").replace("\xa0", " ")
            texto = re.sub(r"\s+", " ", texto).strip()
            celulas.append(texto)
        if any(celulas):
            saida.append(celulas)
    return saida


def rotulos(html: str) -> dict[str, str]:
    tabela = linhas(html)
    achados: dict[str, str] = {}
    for i, celulas in enumerate(tabela[:-1]):
        if not celulas or not any(c.endswith(":") for c in celulas):
            continue
        if not all(c == "" or c.endswith(":") for c in celulas):
            continue
        valores = tabela[i + 1]
        for rotulo, valor in zip(celulas, valores):
            chave = rotulo.rstrip(":").strip()
            if chave:
                achados[chave] = valor.strip()
    return achados


def so_digitos(valor: str) -> str:
    digitos = re.sub(r"\D", "", valor or "")
    return digitos if len(digitos) == 14 else ""


def natureza(cnpj: str) -> tuple[str, str]:
    if not cnpj:
        return "", ""
    try:
        bruto = obter(CNPJ_API.format(cnpj=cnpj))
    except urllib.error.HTTPError as erro:
        return "", f"CNPJ {cnpj} sem retorno ({erro.code})"
    dados = json.loads(bruto)
    codigo = str(dados.get("codigo_natureza_juridica") or "")
    texto = str(dados.get("natureza_juridica") or "")
    return f"{codigo} {texto}".strip(), ""


def setor(natureza_juridica: str) -> str:
    codigo = re.match(r"(\d+)", natureza_juridica)
    if not codigo:
        return ""
    numero = int(codigo.group(1))
    if numero < 2000 or numero in {2011, 2038}:
        return "Público"
    if 3000 <= numero < 4000:
        return "Privado sem fins lucrativos"
    if numero == 2143:
        return "Cooperativa"
    if 2000 <= numero < 3000:
        return "Privado"
    return "Outro"


def main() -> None:
    base = pd.read_csv(
        ORIGEM,
        sep=";",
        usecols=["CODESTAB", "CODMUNNASC"],
        dtype=str,
    )
    em_poa = base[base["CODMUNNASC"].eq(MUNICIPIO)].copy()
    em_poa["CODESTAB"] = em_poa["CODESTAB"].fillna("").str.strip()
    contagem = (
        em_poa.loc[em_poa["CODESTAB"].ne(""), "CODESTAB"]
        .value_counts()
        .rename_axis("CNES")
        .reset_index(name="nascidos")
    )

    linhas_saida = []
    for _, item in contagem.iterrows():
        cnes = str(item["CNES"]).zfill(7)
        unidade = f"{MUNICIPIO}{cnes}"
        ficha = rotulos(obter(FICHA.format(unidade=unidade)))
        time.sleep(0.2)
        basico = rotulos(obter(BASICO.format(unidade=unidade)))
        time.sleep(0.2)
        cnpj_estabelecimento = so_digitos(basico.get("CNPJ", ""))
        cnpj_mantenedora = so_digitos(basico.get("CNPJ Mantenedora", ""))
        cnpj = cnpj_estabelecimento or cnpj_mantenedora
        origem_cnpj = "estabelecimento" if cnpj_estabelecimento else "mantenedora" if cnpj else ""
        texto, aviso = natureza(cnpj)
        time.sleep(0.3)
        linhas_saida.append(
            {
                "CNES": cnes,
                "Estabelecimento": ficha.get("Nome", ""),
                "Tipo": ficha.get("Tipo Estabelecimento", ""),
                "Gestão": ficha.get("Gestão", ""),
                "Nascidos": int(item["nascidos"]),
                "CNPJ usado": cnpj,
                "Origem do CNPJ": origem_cnpj,
                "Natureza jurídica": texto,
                "Setor": setor(texto),
                "Aviso": aviso,
            }
        )
        print(cnes, ficha.get("Nome", ""), setor(texto) or aviso)

    saida = pd.DataFrame(linhas_saida).sort_values("Nascidos", ascending=False)
    saida.to_csv(DESTINO, sep=";", index=False)
    print(f"\n{len(saida)} estabelecimentos em {DESTINO}")


if __name__ == "__main__":
    main()
