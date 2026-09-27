"""Filtra o microdado nacional do SINASC para residentes do Rio Grande do Sul.

O código IBGE do município começa com a UF. No RS esse prefixo é 43, então
o recorte usa CODMUNRES começando com 43.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path


UF_RS = "43"


def prefixo_uf(codigo: str | None) -> str:
    return (codigo or "").strip()[:2]


def filtrar(origem: Path, destino: Path) -> dict[str, int]:
    n_total = n_res = n_nasc = n_ambos = n_res_fora = n_nasc_fora = 0
    mun_res: Counter[str] = Counter()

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
            residente_rs = prefixo_uf(linha.get("CODMUNRES")) == UF_RS
            nascido_rs = prefixo_uf(linha.get("CODMUNNASC")) == UF_RS

            if residente_rs:
                n_res += 1
                escritor.writerow(linha)
                mun_res[linha.get("CODMUNRES", "").strip()] += 1
                if not nascido_rs:
                    n_res_fora += 1
            if nascido_rs:
                n_nasc += 1
                if not residente_rs:
                    n_nasc_fora += 1
            if residente_rs and nascido_rs:
                n_ambos += 1

    return {
        "total_nacional": n_total,
        "residentes_rs": n_res,
        "nascidos_no_rs": n_nasc,
        "residentes_e_nascidos_no_rs": n_ambos,
        "residentes_rs_nascidos_fora": n_res_fora,
        "nascidos_no_rs_residentes_fora": n_nasc_fora,
        "municipios_residencia_rs": len(mun_res),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera o recorte do SINASC com mães residentes no Rio Grande do Sul."
    )
    parser.add_argument(
        "origem",
        type=Path,
        help="CSV nacional do SINASC (separado por ponto e vírgula).",
    )
    parser.add_argument(
        "-o",
        "--destino",
        type=Path,
        default=Path("SINASC_2020_RS.csv"),
        help="CSV de saída. Padrão: SINASC_2020_RS.csv",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.origem.is_file():
        raise SystemExit(f"Arquivo de origem não encontrado: {args.origem}")

    resumo = filtrar(args.origem, args.destino)
    print(f"arquivo_gerado={args.destino}")
    for chave, valor in resumo.items():
        print(f"{chave}={valor}")


if __name__ == "__main__":
    main()
