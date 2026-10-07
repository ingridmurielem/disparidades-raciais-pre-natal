"""Filtra o CSV do RS para mães residentes em Porto Alegre.

Use depois do filtrar_rs.py. O código IBGE de Porto Alegre é 431490.
Remove `DTRECORIGA` (vazia) e `CONTADOR` (índice do registro, sem uso analítico).
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

COD_POA = "431490"
COLUNAS_EXCLUIDAS = {"DTRECORIGA", "CONTADOR"}


def destino_padrao(origem: Path) -> Path:
    nome = origem.stem.replace("_RS", "_POA").replace("-RS", "-POA")
    if nome == origem.stem:
        nome = f"{origem.stem}_POA"
    return origem.with_name(f"{nome}{origem.suffix}")


def filtrar(origem: Path, destino: Path) -> tuple[int, int]:
    total = escritos = 0
    with origem.open(newline="", encoding="utf-8") as entrada, destino.open(
        "w", newline="", encoding="utf-8"
    ) as saida:
        leitor = csv.DictReader(entrada, delimiter=";")
        if not leitor.fieldnames or "CODMUNRES" not in leitor.fieldnames:
            raise ValueError("CSV de origem precisa da coluna CODMUNRES.")

        colunas = [c for c in leitor.fieldnames if c not in COLUNAS_EXCLUIDAS]
        escritor = csv.DictWriter(
            saida,
            fieldnames=colunas,
            delimiter=";",
            quoting=csv.QUOTE_ALL,
            lineterminator="\n",
            extrasaction="ignore",
        )
        escritor.writeheader()

        for linha in leitor:
            total += 1
            if (linha.get("CODMUNRES") or "").strip()[:6] == COD_POA:
                escritor.writerow(linha)
                escritos += 1

    return total, escritos


def main() -> None:
    parser = argparse.ArgumentParser(
        description="A partir do CSV do RS, gera o recorte de Porto Alegre."
    )
    parser.add_argument(
        "origem",
        type=Path,
        nargs="?",
        default=Path("planilhas/SINASC_2020_RS.csv"),
        help="CSV já filtrado do RS. Padrão: planilhas/SINASC_2020_RS.csv",
    )
    parser.add_argument(
        "-o",
        "--destino",
        type=Path,
        default=None,
        help="CSV de saída. Padrão: troca _RS por _POA no nome do arquivo.",
    )
    args = parser.parse_args()
    if not args.origem.is_file():
        raise SystemExit(f"Arquivo de origem não encontrado: {args.origem}")

    destino = args.destino or destino_padrao(args.origem)
    total, escritos = filtrar(args.origem, destino)
    print(f"arquivo_gerado={destino}")
    print(f"linhas_rs={total}")
    print(f"residentes_poa={escritos}")


if __name__ == "__main__":
    main()
