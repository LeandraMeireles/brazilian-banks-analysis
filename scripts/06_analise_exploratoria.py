
from pathlib import Path

import pandas as pd


# 1. CONFIGURAÇÕES


RAIZ_PROJETO = Path(__file__).resolve().parent.parent

PASTA_ENTRADA = RAIZ_PROJETO / "data" / "processed"
PASTA_SAIDA = RAIZ_PROJETO / "data" / "processed"

ARQUIVO_ENTRADA = (
    PASTA_ENTRADA / "bancos_consolidados_2025.csv"
)

# Períodos inicial e final para medir a evolução
PERIODO_INICIAL = "202503"
PERIODO_FINAL = "202512"


# 2. IMPORTAÇÃO DOS DADOS


print("=" * 65)
print("ANÁLISE EXPLORATÓRIA DOS BANCOS")
print("=" * 65)

if not ARQUIVO_ENTRADA.exists():
    raise FileNotFoundError(
        f"Arquivo não encontrado: {ARQUIVO_ENTRADA}"
    )

base = pd.read_csv(
    ARQUIVO_ENTRADA,
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
    dtype={
        "Periodo": str,
        "Código": str
    }
)

print("\nBASE IMPORTADA")
print(f"Registros: {len(base)}")
print(f"Bancos: {base['Banco'].nunique()}")
print(f"Períodos: {base['Periodo'].nunique()}")


# 3. CÁLCULO DOS INDICADORES FINANCEIROS

# Participação da carteira de crédito no ativo total
base["Indice Carteira de Credito (%)"] = (
    base["Carteira de Crédito"]
    / base["Ativo Total"]
) * 100


# Participação dos títulos no ativo total
base["Indice Titulos (%)"] = (
    base["Títulos e Valores Mobiliários"]
    / base["Ativo Total"]
) * 100


# Participação do patrimônio líquido no ativo total
base["Indice Capital Proprio (%)"] = (
    base["Patrimônio Líquido"]
    / base["Ativo Total"]
) * 100


# Participação das captações no passivo exigível
base["Indice Captacoes (%)"] = (
    base["Captações"]
    / base["Passivo Exigível"]
) * 100


# 4. EVOLUÇÃO FINANCEIRA ENTRE MARÇO E DEZEMBRO


indicadores_evolucao = [
    "Ativo Total",
    "Carteira de Crédito",
    "Títulos e Valores Mobiliários",
    "Patrimônio Líquido",
    "Captações"
]

registros = []

for banco, grupo in base.groupby("Banco"):

    grupo = grupo.set_index("Periodo")

    if (
        PERIODO_INICIAL not in grupo.index
        or PERIODO_FINAL not in grupo.index
    ):
        raise ValueError(
            f"Períodos incompletos para o banco {banco}."
        )

    inicial = grupo.loc[PERIODO_INICIAL]
    final = grupo.loc[PERIODO_FINAL]

    resultado = {
        "Banco": banco
    }

    for indicador in indicadores_evolucao:

        valor_inicial = inicial[indicador]
        valor_final = final[indicador]

        crescimento = (
            (valor_final / valor_inicial) - 1
        ) * 100

        resultado[
            f"Crescimento {indicador} (%)"
        ] = crescimento

    # Soma dos quatro resultados trimestrais
    lucro_anual = grupo[
        "Lucro Líquido Trimestral"
    ].sum()

    resultado["Lucro Líquido Anual"] = lucro_anual

    registros.append(resultado)


comparativo = pd.DataFrame(registros)


# 5. ORGANIZAÇÃO DAS TABELAS

colunas_indicadores = [
    "Banco",
    "Periodo",
    "Ativo Total",
    "Carteira de Crédito",
    "Títulos e Valores Mobiliários",
    "Patrimônio Líquido",
    "Captações",
    "Lucro Líquido Trimestral",
    "Indice Carteira de Credito (%)",
    "Indice Titulos (%)",
    "Indice Capital Proprio (%)",
    "Indice Captacoes (%)"
]

indicadores = base[colunas_indicadores].copy()

indicadores = indicadores.sort_values(
    ["Banco", "Periodo"]
).reset_index(drop=True)



# 6. EXIBIÇÃO DOS RESULTADOS


print("\n" + "=" * 65)
print("INDICADORES FINANCEIROS POR BANCO E PERÍODO")
print("=" * 65)

print(
    indicadores.round(2).to_string(index=False)
)


print("\n" + "=" * 65)
print("CRESCIMENTO FINANCEIRO E RESULTADO ANUAL")
print("=" * 65)

print(
    comparativo.round(2).to_string(index=False)
)


# 7. EXPORTAÇÃO DOS RESULTADOS


PASTA_SAIDA.mkdir(
    parents=True,
    exist_ok=True
)

arquivo_indicadores = (
    PASTA_SAIDA / "indicadores_financeiros_2025.csv"
)

arquivo_comparativo = (
    PASTA_SAIDA / "comparativo_anual_2025.csv"
)

indicadores.to_csv(
    arquivo_indicadores,
    sep=";",
    index=False,
    encoding="utf-8-sig",
    decimal=","
)

comparativo.to_csv(
    arquivo_comparativo,
    sep=";",
    index=False,
    encoding="utf-8-sig",
    decimal=","
)


# 8. FINALIZAÇÃO


print("\n" + "=" * 65)
print("ANÁLISE EXPLORATÓRIA CONCLUÍDA")
print("=" * 65)

print("\nArquivos gerados:")

print(f"1. {arquivo_indicadores}")
print(f"2. {arquivo_comparativo}")

print("\nQuantidade de indicadores por período:")
print(len(indicadores))

print("\nQuantidade de bancos no comparativo anual:")
print(len(comparativo))
