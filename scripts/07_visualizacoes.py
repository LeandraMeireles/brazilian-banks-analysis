
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# ==========================================
# 1. CONFIGURAÇÕES INICIAIS
# ==========================================

RAIZ_PROJETO = Path(__file__).resolve().parent.parent

PASTA_DADOS = RAIZ_PROJETO / "data" / "processed"
PASTA_GRAFICOS = RAIZ_PROJETO / "reports" / "figures"

PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

ARQUIVO_INDICADORES = PASTA_DADOS / "indicadores_financeiros_2025.csv"
ARQUIVO_COMPARATIVO = PASTA_DADOS / "comparativo_anual_2025.csv"

# Configuração visual
plt.style.use("seaborn-v0_8-whitegrid")

plt.rcParams["figure.figsize"] = (12, 7)
plt.rcParams["font.size"] = 10
plt.rcParams["axes.titlesize"] = 15
plt.rcParams["axes.labelsize"] = 11
plt.rcParams["figure.dpi"] = 100


# ==========================================
# 2. IMPORTAÇÃO DOS DADOS
# ==========================================

print("=" * 55)
print("VISUALIZAÇÃO DOS DADOS FINANCEIROS")
print("=" * 55)

indicadores = pd.read_csv(
    ARQUIVO_INDICADORES,
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
    dtype={"Periodo": str, "Código": str}
)

comparativo = pd.read_csv(
    ARQUIVO_COMPARATIVO,
    sep=";",
    encoding="utf-8-sig",
    decimal=","
)

# Ordenar os dados
indicadores = indicadores.sort_values(["Banco", "Periodo"])

bancos = indicadores["Banco"].unique()

# Converter R$ mil para R$ bilhões
indicadores["Ativo Bilhoes"] = indicadores["Ativo Total"] / 1_000_000

indicadores["Credito Bilhoes"] = (
    indicadores["Carteira de Crédito"] / 1_000_000
)

indicadores["Lucro Milhoes"] = (
    indicadores["Lucro Líquido Trimestral"] / 1_000
)

print("\nDADOS IMPORTADOS")
print(f"Bancos encontrados: {len(bancos)}")
print(f"Registros: {len(indicadores)}")

print("\nBancos:")
for banco in bancos:
    print(f"- {banco}")


# ==========================================
# 3. GRÁFICO 1 - EVOLUÇÃO DO ATIVO TOTAL
# ==========================================

print("\nGerando gráfico 1...")

fig, ax = plt.subplots()

for banco in bancos:

    dados_banco = indicadores[
        indicadores["Banco"] == banco
    ]

    ax.plot(
        dados_banco["Periodo"],
        dados_banco["Ativo Bilhoes"],
        marker="o",
        linewidth=2,
        label=banco
    )

ax.set_title("Evolução do Ativo Total dos Bancos - 2025")
ax.set_xlabel("Período")
ax.set_ylabel("Ativo Total (R$ bilhões)")

ax.set_xticks(["202503", "202506", "202509", "202512"])
ax.set_xticklabels(["Março", "Junho", "Setembro", "Dezembro"])

ax.legend(title="Instituição")
ax.grid(True, alpha=0.3)

fig.tight_layout()

fig.savefig(
    PASTA_GRAFICOS / "01_evolucao_ativo_total.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

# 4. GRÁFICO 2 - CARTEIRA DE CRÉDITO


print("Gerando gráfico 2...")

fig, ax = plt.subplots()

for banco in bancos:

    dados_banco = indicadores[
        indicadores["Banco"] == banco
    ]

    ax.plot(
        dados_banco["Periodo"],
        dados_banco["Credito Bilhoes"],
        marker="o",
        linewidth=2,
        label=banco
    )

ax.set_title("Evolução da Carteira de Crédito - 2025")
ax.set_xlabel("Período")
ax.set_ylabel("Carteira de Crédito (R$ bilhões)")

ax.set_xticks(["202503", "202506", "202509", "202512"])
ax.set_xticklabels(["Março", "Junho", "Setembro", "Dezembro"])

ax.legend(title="Instituição")
ax.grid(True, alpha=0.3)

fig.tight_layout()

fig.savefig(
    PASTA_GRAFICOS / "02_carteira_credito.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# 5. GRÁFICO 3 - LUCRO LÍQUIDO TRIMESTRAL


print("Gerando gráfico 3...")

fig, ax = plt.subplots()

for banco in bancos:

    dados_banco = indicadores[
        indicadores["Banco"] == banco
    ]

    ax.plot(
        dados_banco["Periodo"],
        dados_banco["Lucro Milhoes"],
        marker="o",
        linewidth=2,
        label=banco
    )

ax.set_title("Lucro Líquido Trimestral - 2025")
ax.set_xlabel("Trimestre")
ax.set_ylabel("Lucro Líquido (R$ milhões)")

ax.set_xticks(["202503", "202506", "202509", "202512"])
ax.set_xticklabels(["1º Trimestre", "2º Trimestre", "3º Trimestre", "4º Trimestre"])

ax.legend(title="Instituição")
ax.grid(True, alpha=0.3)

fig.tight_layout()

fig.savefig(
    PASTA_GRAFICOS / "03_lucro_liquido_trimestral.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# 6. GRÁFICO 4 - CRESCIMENTO DOS INDICADORES


print("Gerando gráfico 4...")

colunas_crescimento = {
    "Crescimento Ativo Total (%)": "Ativo Total",
    "Crescimento Carteira de Crédito (%)": "Carteira de Crédito",
    "Crescimento Títulos e Valores Mobiliários (%)": "Títulos e Valores Mobiliários",
    "Crescimento Patrimônio Líquido (%)": "Patrimônio Líquido",
    "Crescimento Captações (%)": "Captações"
}

fig, ax = plt.subplots(figsize=(14, 8))

posicoes = np.arange(len(colunas_crescimento))
largura = 0.18

for i, banco in enumerate(bancos):

    dados_banco = comparativo[
        comparativo["Banco"] == banco
    ]

    if dados_banco.empty:
        continue

    valores = [
        dados_banco.iloc[0][coluna]
        for coluna in colunas_crescimento
    ]

    ax.bar(
        posicoes + i * largura,
        valores,
        largura,
        label=banco
    )

ax.set_title("Crescimento dos Indicadores Financeiros - 2025")
ax.set_xlabel("Indicadores")
ax.set_ylabel("Crescimento (%)")

ax.set_xticks(posicoes + largura * (len(bancos) - 1) / 2)
ax.set_xticklabels(
    list(colunas_crescimento.values()),
    rotation=15,
    ha="right"
)

ax.axhline(y=0, linewidth=0.8)
ax.legend(title="Instituição")

fig.tight_layout()

fig.savefig(
    PASTA_GRAFICOS / "04_crescimento_indicadores.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# 7. GRÁFICO 5 - COMPOSIÇÃO DOS ATIVOS


print("Gerando gráfico 5...")

# Selecionar os dados de dezembro de 2025
dados_dezembro = indicadores[
    indicadores["Periodo"] == "202512"
].copy()

# Converter os valores para bilhões
dados_dezembro["Credito"] = (
    dados_dezembro["Carteira de Crédito"] / 1_000_000
)

dados_dezembro["Titulos"] = (
    dados_dezembro["Títulos e Valores Mobiliários"] / 1_000_000
)

dados_dezembro["Outros Ativos"] = (
    dados_dezembro["Ativo Total"]
    - dados_dezembro["Carteira de Crédito"]
    - dados_dezembro["Títulos e Valores Mobiliários"]
) / 1_000_000

fig, ax = plt.subplots(figsize=(12, 7))

x = np.arange(len(dados_dezembro))

ax.bar(
    x,
    dados_dezembro["Credito"],
    label="Carteira de Crédito"
)

ax.bar(
    x,
    dados_dezembro["Titulos"],
    bottom=dados_dezembro["Credito"],
    label="Títulos e Valores Mobiliários"
)

ax.bar(
    x,
    dados_dezembro["Outros Ativos"],
    bottom=(
        dados_dezembro["Credito"]
        + dados_dezembro["Titulos"]
    ),
    label="Outros Ativos"
)

ax.set_title("Composição do Ativo Total - Dezembro de 2025")
ax.set_xlabel("Instituição Financeira")
ax.set_ylabel("Valor (R$ bilhões)")

ax.set_xticks(x)
ax.set_xticklabels(dados_dezembro["Banco"])

ax.legend(title="Composição")
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()

fig.savefig(
    PASTA_GRAFICOS / "05_composicao_ativos.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)



# 8. FINALIZAÇÃO


print("\n" + "=" * 55)
print("VISUALIZAÇÕES CONCLUÍDAS!")
print("=" * 55)

print(f"\nOs gráficos foram salvos em:")
print(PASTA_GRAFICOS)

print("\nArquivos gerados:")

for arquivo in sorted(PASTA_GRAFICOS.glob("*.png")):
    print(f"- {arquivo.name}")

print("\nTotal de gráficos:", len(list(PASTA_GRAFICOS.glob("*.png"))))
