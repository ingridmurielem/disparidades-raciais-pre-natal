# SINASC — Rio Grande do Sul e Porto Alegre

Microdados de nascidos vivos do [SINASC](https://datasus.saude.gov.br/) (Sistema de Informações sobre Nascidos Vivos).

O arquivo nacional passa por dois filtros: primeiro o Rio Grande do Sul (`CODMUNRES` começa com `43`) e depois Porto Alegre (`CODMUNRES` = `431490`). No recorte de POA saem `DTRECORIGA` (100% vazia) e `CONTADOR` (índice do registro).

Recorte: **2018–2022**. Inclui o ano do encerramento da emergência nacional (ESPIN), em maio de 2022.

## Planilhas (`planilhas/`)

| Ano | RS (residência da mãe) | Porto Alegre |
|---|---:|---:|
| 2018 | 140.047 | 17.579 |
| 2019 | 134.596 | 16.520 |
| 2020 | 130.742 | 15.687 |
| 2021 | 124.446 | 14.153 |
| 2022 | 120.942 | 13.679 |

```bash
python3 filtrar_rs.py /caminho/SINASC_2022.csv -o planilhas/sinasc_2022_RS.csv
python3 filtrar_poa.py planilhas/sinasc_2022_RS.csv -o planilhas/sinasc_2022_POA.csv
```

## Filtro

| Critério | Variável | Valor |
|---|---|---|
| Residência da mãe no RS | `CODMUNRES` | começa com `43` |
| Residência da mãe em Porto Alegre | `CODMUNRES` | `431490` |

No SINASC, o código do município já inclui a UF. Por isso `43` seleciona o Rio Grande do Sul.

## Fonte

DATASUS / SINASC 2018–2022.

## Notebooks

| Arquivo | Conteúdo |
|---|---|
| `notebooks/04_5_limpeza.ipynb` | Importação, unificação 2018–2022, faltantes, variáveis de análise |
| `notebooks/04_6_dashboards.ipynb` | Painéis: pré-natal × cesárea × baixo peso; períodos da pandemia/ESPIN; população negra |
| `notebooks/04_7_kmeans.ipynb` | K-médias no perfil da gestação (idade, consultas, semanas, peso); cesárea, baixo peso e raça só na leitura |
| `notebooks/04_8_classificadores.ipynb` | Árvore de decisão, floresta aleatória e Naive Bayes para a via de parto; teste em 2022 |

As figuras saem em `figuras/`. A base limpa é `planilhas/sinasc_poa_2018_2022_limpo.csv`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/04_6_dashboards.ipynb
```
