
import sys
from pathlib import Path

import pandas as pd


# 1. CONFIGURAÇÕES

sys.stdout.reconfigure(encoding="utf-8")

RAIZ_PROJETO = Path(__file__).resolve().parent.parent

PASTA_ENTRADA = RAIZ_PROJETO / "data" / "raw" / "manual"
PASTA_SAIDA = RAIZ_PROJETO / "data" / "processed"

PERIODOS = ["202503", "202506", "202509", "202512"]

BANCOS = {
    "10069": "Itaú Unibanco",
    "49906": "Banco do Brasil",
    "10045": "Bradesco",
    "30379": "Santander Brasil",
}

INDICADORES = [
    "Ativo Total",
    "Carteira de Crédito",
    "Títulos e Valores Mobiliários",
    "Passivo Exigível",
    "Captações",
    "Patrimônio Líquido",
    "Lucro Líquido",
]

COLUNAS_FINAIS = [
    "Banco",
    "Código",
    "Periodo",
    "Ativo Total",
    "Carteira de Crédito",
    "Títulos e Valores Mobiliários",
    "Passivo Exigível",
    "Captações",
    "Patrimônio Líquido",
    "Lucro Líquido",
    "Lucro Líquido Trimestral",
]


# 2. FUNÇÕES AUXILIARES

def converter_numero(coluna):
    """
    Converte números do CSV para formato numérico.

    Exemplo:
    '2.741.499.329' -> 2741499329

    'NI' -> NaN
    """

    coluna = coluna.astype("string").str.strip()

    coluna = coluna.replace({
        "NI": pd.NA,
        "": pd.NA
    })

    coluna = coluna.str.replace(".", "", regex=False)

    return pd.to_numeric(coluna, errors="raise")


def obter_data(periodo):
    """Transforma AAAAMM em MM/AAAA."""
    return f"{periodo[4:]}/{periodo[:4]}"


def carregar_arquivo(periodo):

    nome_arquivo = f"resumo_tipo2_{periodo}.csv"
    caminho = PASTA_ENTRADA / nome_arquivo

    if not caminho.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {caminho}"
        )

    print(f"\nLendo arquivo: {nome_arquivo}")

    df = pd.read_csv(
        caminho,
        sep=";",
        encoding="utf-8-sig",
        dtype=str
    )

    # Remover colunas vazias criadas pelo CSV
    colunas_fantasma = [
        coluna for coluna in df.columns
        if coluna.startswith("Unnamed")
    ]

    df = df.drop(columns=colunas_fantasma)

    # Manter somente linhas que representam instituições
    df = df[df["Data"].notna()].copy()

    # Verificar se a data corresponde ao arquivo
    data_esperada = obter_data(periodo)

    datas_encontradas = df["Data"].unique().tolist()

    if datas_encontradas != [data_esperada]:
        raise ValueError(
            f"Data inesperada em {nome_arquivo}: "
            f"{datas_encontradas}"
        )

    # Selecionar os quatro bancos
    df["Código"] = df["Código"].astype(str).str.strip()

    df = df[df["Código"].isin(BANCOS)].copy()

    if len(df) != 4:
        raise ValueError(
            f"Esperados 4 bancos em {nome_arquivo}, "
            f"mas foram encontrados {len(df)}."
        )

    # Converter indicadores financeiros
    for coluna in INDICADORES:
        df[coluna] = converter_numero(df[coluna])

    df["Banco"] = df["Código"].map(BANCOS)
    df["Periodo"] = periodo
    df["Trimestre"] = int(periodo[4:6]) // 3

    print(f"Instituições selecionadas: {len(df)}")

    return df[
        ["Banco", "Código", "Periodo", "Trimestre"]
        + INDICADORES
    ]


# 3. IMPORTAÇÃO E CONSOLIDAÇÃO

print("=" * 65)
print("TRATAMENTO DOS DADOS FINANCEIROS")
print("=" * 65)

partes = []

for periodo in PERIODOS:
    dados = carregar_arquivo(periodo)
    partes.append(dados)

base = pd.concat(partes, ignore_index=True)

base = base.sort_values(
    ["Código", "Periodo"]
).reset_index(drop=True)



# 4. VERIFICAÇÕES DE QUALIDADE

print("\nVERIFICAÇÃO DA BASE")

print(f"Total de registros: {len(base)}")

print(
    f"Total de bancos: {base['Código'].nunique()}"
)

print(
    f"Total de períodos: {base['Periodo'].nunique()}"
)

duplicados = base.duplicated(
    subset=["Código", "Periodo"]
).sum()

if duplicados > 0:
    raise ValueError(
        f"Foram encontrados {duplicados} registros duplicados."
    )

print("Duplicidades: nenhuma.")

for coluna in INDICADORES:
    quantidade = base[coluna].isna().sum()

    print(f"{coluna}: {quantidade} valores ausentes")


# 5. CÁLCULO DO LUCRO LÍQUIDO TRIMESTRAL

base["Lucro Líquido Trimestral"] = pd.NA

for codigo, grupo in base.groupby("Código"):

    grupo = grupo.sort_values("Periodo")

    indices = grupo.index.tolist()

    lucro_marco = grupo.loc[
        grupo["Periodo"] == "202503",
        "Lucro Líquido"
    ].iloc[0]

    lucro_junho = grupo.loc[
        grupo["Periodo"] == "202506",
        "Lucro Líquido"
    ].iloc[0]

    lucro_setembro = grupo.loc[
        grupo["Periodo"] == "202509",
        "Lucro Líquido"
    ].iloc[0]

    lucro_dezembro = grupo.loc[
        grupo["Periodo"] == "202512",
        "Lucro Líquido"
    ].iloc[0]

    if pd.isna(lucro_marco) or pd.isna(lucro_junho):
        raise ValueError(
            f"Lucro ausente no primeiro semestre: {codigo}"
        )

    if pd.isna(lucro_setembro) or pd.isna(lucro_dezembro):
        raise ValueError(
            f"Lucro ausente no segundo semestre: {codigo}"
        )

    # 1º trimestre
    base.loc[
        grupo.index[0],
        "Lucro Líquido Trimestral"
    ] = lucro_marco

    # 2º trimestre
    indice_junho = grupo.index[
        grupo["Periodo"] == "202506"
    ][0]

    base.loc[
        indice_junho,
        "Lucro Líquido Trimestral"
    ] = lucro_junho - lucro_marco

    # 3º trimestre
    indice_setembro = grupo.index[
        grupo["Periodo"] == "202509"
    ][0]

    base.loc[
        indice_setembro,
        "Lucro Líquido Trimestral"
    ] = lucro_setembro

    # 4º trimestre
    indice_dezembro = grupo.index[
        grupo["Periodo"] == "202512"
    ][0]

    base.loc[
        indice_dezembro,
        "Lucro Líquido Trimestral"
    ] = lucro_dezembro - lucro_setembro


base["Lucro Líquido Trimestral"] = pd.to_numeric(
    base["Lucro Líquido Trimestral"],
    errors="raise"
)




# 6. TESTE CONTÁBIL

base["Diferenca Contabil"] = (
    base["Ativo Total"]
    - base["Passivo Exigível"]
    - base["Patrimônio Líquido"]
)

divergencias = base[
    base["Diferenca Contabil"] != 0
].copy()

if not divergencias.empty:

    print("\nDIVERGÊNCIAS CONTÁBEIS ENCONTRADAS:")

    print(
        divergencias[
            [
                "Banco",
                "Periodo",
                "Diferenca Contabil"
            ]
        ].to_string(index=False)
    )

    # Tolerância de R$ 1 mil
    if (divergencias["Diferenca Contabil"].abs() <= 1).all():
        print(
            "\nValidação contábil aprovada com tolerância "
            "de R$ 1 mil."
        )
    else:
        raise ValueError(
            "Existem diferenças contábeis superiores "
            "à tolerância permitida."
        )

else:
    print("\nValidação contábil: aprovada.")


# 7. ORGANIZAÇÃO FINAL

base = base.sort_values(
    ["Banco", "Periodo"]
).reset_index(drop=True)

base = base[
    COLUNAS_FINAIS + ["Diferenca Contabil"]
]

# 8. EXPORTAÇÃO

PASTA_SAIDA.mkdir(
    parents=True,
    exist_ok=True
)

arquivo_saida = (
    PASTA_SAIDA / "bancos_consolidados_2025.csv"
)

base.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig",
    decimal=","
)

print("\n" + "=" * 65)
print("TRATAMENTO CONCLUÍDO")
print("=" * 65)

print(f"Registros exportados: {len(base)}")
print(f"Arquivo salvo em: {arquivo_saida}")

print("\nPRÉVIA DA BASE:")
print(base.to_string(index=False))

