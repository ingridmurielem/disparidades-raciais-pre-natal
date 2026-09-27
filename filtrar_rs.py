"""Filtra o microdado nacional do SINASC para residentes do Rio Grande do Sul.

O código IBGE do município começa com a UF. No RS esse prefixo é 43, então
o recorte usa CODMUNRES começando com 43.
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path


UF_RS = "43"
_ANO = re.compile(r"(?:19|20)\d{2}")


def prefixo_uf(codigo: str | None) -> str:
    return (codigo or "").strip()[:2]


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
    return Path(f"sinasc_{ano}_RS.csv")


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
        default=None,
        help="CSV de saída. Padrão: sinasc_<ano>_RS.csv, com o ano do arquivo de origem.",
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
