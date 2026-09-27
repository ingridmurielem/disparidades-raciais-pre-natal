# SINASC 2020 — Rio Grande do Sul

Microdados de nascidos vivos do [SINASC](https://datasus.saude.gov.br/) (Sistema de Informações sobre Nascidos Vivos) filtrados para o Rio Grande do Sul.

O arquivo nacional contém registros de todos os estados. Este recorte mantém apenas mães **residentes no RS**, usando `CODMUNRES` com prefixo `43`.

## Arquivo

- `SINASC_2020_RS.csv` — 130.742 registros, 61 colunas, separado por `;`
- `filtrar_rs.py` — recorte do Brasil para residentes do RS
- `filtrar_poa.py` — recorte para residentes de Porto Alegre (`CODMUNRES` = `431490`)

```bash
python3 filtrar_rs.py /caminho/SINASC_2020.csv -o SINASC_2020_RS.csv
python3 filtrar_poa.py SINASC_2020_RS.csv
```

## Filtro

| Critério | Variável | Valor |
|---|---|---|
| Residência da mãe no RS | `CODMUNRES` | começa com `43` |
| Residência da mãe em Porto Alegre | `CODMUNRES` | `431490` |

No SINASC, o código do município já inclui a UF. Por isso `43` seleciona o Rio Grande do Sul.

## Fonte

DATASUS / SINASC 2020. Recorte feito a partir do arquivo nacional `SINASC_2020.csv`.
