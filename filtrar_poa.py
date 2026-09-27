"""Filtra o SINASC para mães residentes em Porto Alegre.

O código IBGE de Porto Alegre é 431490. O recorte usa CODMUNRES igual a
esse código (aceita também a forma de 7 dígitos, 4314900).
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


COD_POA = "431490"
_ANO = re.compile(r"(?:19|20)\d{2}")


def codigo_municipio(codigo: str | None) -> str:
    return (codigo or "").strip()[:6]


def eh_porto_alegre(codigo: str | None) -> bool:
    return codigo_municipio(codigo) == COD_POA


def ano_no_nome(origem: Path) -> str | None:
    achados = _ANO.findall(origem.stem)
    return achados[-1] if achados else None


def ano_em_dtnasc(origem: Path) -> str | None:
    with origem.open(newline="", encoding="utf-8") as entrada:
        leitor = csv.DictReader(entrada, delimiter=";")
        if not leitor.fieldnames or "DTNASC" not in leitor.fieldnames:
            return None
        for linha in leitor:
            data = (linha.get("DTNASC") or "").strip()
            if len(data) >= 8 and data[-4:].isdigit():
                return data[-4:]
    return None


def destino_padrao(origem: Path) -> Path:
    ano = ano_no_nome(origem) or ano_em_dtnasc(origem)
    if not ano:
        raise SystemExit(
            "Não foi possível identificar o ano do SINASC no nome do arquivo "
            "nem em DTNASC. Informe a saída com -o."
        )
    return Path(f"sinasc_{ano}_POA.csv")


def filtrar(origem: Path, destino: Path) -> dict[str, int]:
    n_total = n_res = n_nasc = n_ambos = n_res_fora = n_nasc_fora = 0

    with origem.open(newline="", encoding="utf-8") as entrada, destino.open(
        "w", newline="", encoding="utf-8"
    ) as saida:
        leitor = csv.DictReader(entrada, delimiter=";")
        if not leitor.fieldnames:
            raise ValueError(f"Arquivo sem cabeçalho: {origem}")
        if "CODMUNRES" not in leitor.fieldnames:
            raise ValueError("Coluna CODMUNRES não encontrada no arquivo de origem.")

        escritor = csv.DictWriter(
            saida,
            fieldnames=leitor.fieldnames,
            delimiter=";",
            quoting=csv.QUOTE_ALL,
            lineterminator="\n",
        )
        escritor.writeheader()

        for linha in leitor:
            n_total += 1
            residente_poa = eh_porto_alegre(linha.get("CODMUNRES"))
            nascido_poa = eh_porto_alegre(linha.get("CODMUNNASC"))

            if residente_poa:
                n_res += 1
                escritor.writerow(linha)
                if not nascido_poa:
                    n_res_fora += 1
            if nascido_poa:
                n_nasc += 1
                if not residente_poa:
                    n_nasc_fora += 1
            if residente_poa and nascido_poa:
                n_ambos += 1

    return {
        "linhas_na_origem": n_total,
        "residentes_poa": n_res,
        "nascidos_em_poa": n_nasc,
        "residentes_e_nascidos_em_poa": n_ambos,
        "residentes_poa_nascidos_fora": n_res_fora,
        "nascidos_em_poa_residentes_fora": n_nasc_fora,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera o recorte do SINASC com mães residentes em Porto Alegre."
    )
    parser.add_argument(
        "origem",
        type=Path,
        nargs="?",
        default=Path("SINASC_2020_RS.csv"),
        help="CSV do SINASC (nacional ou RS). Padrão: SINASC_2020_RS.csv",
    )
    parser.add_argument(
        "-o",
        "--destino",
        type=Path,
        default=None,
        help="CSV de saída. Padrão: sinasc_<ano>_POA.csv",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.origem.is_file():
        raise SystemExit(f"Arquivo de origem não encontrado: {args.origem}")

    destino = args.destino or destino_padrao(args.origem)
    resumo = filtrar(args.origem, destino)
    print(f"arquivo_gerado={destino}")
    for chave, valor in resumo.items():
        print(f"{chave}={valor}")


if __name__ == "__main__":
    main()
