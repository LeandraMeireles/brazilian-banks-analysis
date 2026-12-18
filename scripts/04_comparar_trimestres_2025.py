
# Objetivo: comparar os 4 trimestres de 2025 (03, 06, 09 e 12) para os 4 bancos e descobrir como o LUCRO LÍQUIDO do IF.data é acumulado (no ano ou por semestre).
# Fonte dos dados: Banco Central do Brasil, IF.data (https://www3.bcb.gov.br/ifdata/)

import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

# CONFIGURAÇÕES

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA = RAIZ_PROJETO / "data" / "raw" / "manual"
PERIODOS = ["202503", "202506", "202509", "202512"]  # AAAAMM

BANCOS = {
    "10069": "Itaú Unibanco",
    "49906": "Banco do Brasil",
    "10045": "Bradesco",
    "30379": "Santander Brasil",
}

INDICADORES = ["Ativo Total", "Patrimônio Líquido", "Lucro Líquido"]

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)


def converter_numero(coluna):
    """'2.741.499.329' -> 2741499329. 'NI' (não informado) vira vazio (NaN)."""
    limpo = coluna.str.strip().replace("NI", pd.NA)
    limpo = limpo.str.replace(".", "", regex=False)
    return pd.to_numeric(limpo, errors="raise")


def rotulo(periodo):
    """'202506' -> '06/2025' (mesmo formato da coluna Data do arquivo)."""
    return f"{periodo[4:]}/{periodo[:4]}"


def ler_periodo(periodo):
    """Lê o CSV de um trimestre e devolve só os 4 bancos, ou None se faltar o arquivo."""
    arquivo = PASTA / f"resumo_tipo2_{periodo}.csv"
    if not arquivo.exists():
        print(f"[FALTA] {arquivo.name} não encontrado em data/raw/manual/")
        return None

    bruto = pd.read_csv(arquivo, sep=";", encoding="utf-8-sig", dtype=str)
    bruto = bruto.drop(columns=[c for c in bruto.columns if c.startswith("Unnamed")])
    tabela = bruto[bruto["Data"].notna()].copy()  # tira o bloco de totais do final

    datas = sorted(tabela["Data"].unique())
    if datas != [rotulo(periodo)]:
        print(f"[ATENÇÃO] {arquivo.name} traz a(s) data(s) {datas}, mas o nome diz {rotulo(periodo)}."
              " Confira o filtro de data-base no site.")
        return None

    for coluna in INDICADORES:
        tabela[coluna] = converter_numero(tabela[coluna])

    bancos = tabela[tabela["Código"].isin(BANCOS)].copy()
    bancos["Banco"] = bancos["Código"].map(BANCOS)
    bancos["Periodo"] = rotulo(periodo)
    print(f"[OK] {arquivo.name}: {len(bancos)} bancos lidos")
    return bancos[["Banco", "Periodo"] + INDICADORES]


print("=" * 70)
print("LEITURA DOS ARQUIVOS")
print("=" * 70)
partes = [ler_periodo(p) for p in PERIODOS]
partes = [p for p in partes if p is not None]

if not partes:
    print("\nNenhum arquivo válido. Confira os nomes e a pasta.")
    sys.exit(1)

base = pd.concat(partes, ignore_index=True)
ordem_colunas = [rotulo(p) for p in PERIODOS if rotulo(p) in set(base["Periodo"])]
ordem_bancos = list(BANCOS.values())


# TABELAS POR INDICADOR (linhas = bancos, colunas = trimestres)

tabelas = {}
for indicador in INDICADORES:
    tab = base.pivot(index="Banco", columns="Periodo", values=indicador)
    tabelas[indicador] = tab.reindex(index=ordem_bancos, columns=ordem_colunas)
    print("\n" + "=" * 70)
    print(f"{indicador.upper()} (valores como estão no arquivo; unidade a confirmar)")
    print("=" * 70)
    print(tabelas[indicador].to_string(float_format=lambda x: f"{x:,.0f}".replace(",", ".")))


# RAZÕES ENTRE TRIMESTRES DO LUCRO LÍQUIDO

lucro = tabelas["Lucro Líquido"]
print("\n" + "=" * 70)
print("RAZÃO DO LUCRO LÍQUIDO ENTRE TRIMESTRES (numerador / denominador)")
print("=" * 70)

pares = [("06/2025", "03/2025"), ("09/2025", "06/2025"), ("12/2025", "09/2025"), ("12/2025", "06/2025")]
razoes = {}
for num, den in pares:
    if num in lucro.columns and den in lucro.columns:
        razoes[f"{num} / {den}"] = (lucro[num] / lucro[den]).round(2)

if razoes:
    print(pd.DataFrame(razoes).to_string())
else:
    print("Ainda não há dois trimestres para comparar.")

print("\nComo ler (hipóteses para testar, não conclusões):")
print(" - Se o lucro é ACUMULADO NO ANO: 09/06 fica perto de 1,5 e 12/06 perto de 2,0.")
print(" - Se o lucro é SEMESTRAL (recomeça em julho): 09/06 fica perto de 0,5 e 12/06 perto de 1,0.")
print(" - Valores muito diferentes disso: me envie esta saída e investigamos.")
print("\nComparação concluída.")