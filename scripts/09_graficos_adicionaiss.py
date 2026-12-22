

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# 1. CONFIGURAÇÕES INICIAIS


RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "data" / "processed"
PASTA_GRAFICOS = RAIZ_PROJETO / "reports" / "figures"
PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams["figure.figsize"] = (12, 7)
plt.rcParams["font.size"] = 10
plt.rcParams["axes.titlesize"] = 15
plt.rcParams["axes.labelsize"] = 11

# Mesmas cores dos gráficos 01 a 05 (ordem alfabética dos bancos)
CORES = {
    "Banco do Brasil": "#1f77b4",
    "Bradesco": "#ff7f0e",
    "Itaú Unibanco": "#2ca02c",
    "Santander Brasil": "#d62728",
}

PERIODOS = ["202503", "202506", "202509", "202512"]
ROTULOS_PERIODOS = ["Março", "Junho", "Setembro", "Dezembro"]



# 2. IMPORTAÇÃO DOS DADOS


indicadores = pd.read_csv(
    PASTA_DADOS / "indicadores_financeiros_2025.csv",
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
    dtype={"Periodo": str},
).sort_values(["Banco", "Periodo"])

comparativo = pd.read_csv(
    PASTA_DADOS / "comparativo_anual_2025.csv",
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
)

bancos = sorted(indicadores["Banco"].unique())

dez = indicadores[indicadores["Periodo"] == "202512"].set_index("Banco")
lucro_anual = comparativo.set_index("Banco")["Lucro Líquido Anual"]

print("Gerando gráficos adicionais...")


# ==========================================
# 3. GRÁFICO 6 - ROE E ROA (RENTABILIDADE)
#    ROE = lucro anual / patrimônio líquido de dez/2025
#    ROA = lucro anual / ativo total de dez/2025
#    (versões simplificadas: usam o saldo de dezembro, não a média)
# ==========================================

roe = (lucro_anual / dez["Patrimônio Líquido"] * 100).reindex(bancos)
roa = (lucro_anual / dez["Ativo Total"] * 100).reindex(bancos)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5))

for ax, serie, titulo, casas in (
    (ax1, roe, "ROE simplificado\n(lucro anual ÷ patrimônio líquido)", 1),
    (ax2, roa, "ROA simplificado\n(lucro anual ÷ ativo total)", 2),
):
    ordenado = serie.sort_values(ascending=False)
    barras = ax.bar(
        ordenado.index,
        ordenado.values,
        color=[CORES[b] for b in ordenado.index],
    )
    for barra, valor in zip(barras, ordenado.values):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            valor + ordenado.max() * 0.015,
            f"{valor:.{casas}f}%".replace(".", ","),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )
    ax.set_title(titulo, fontsize=12)
    ax.set_ylabel("%")
    ax.set_ylim(0, ordenado.max() * 1.15)
    ax.tick_params(axis="x", rotation=15)
    ax.grid(axis="x", visible=False)
    ax.set_axisbelow(True)

fig.suptitle("Rentabilidade dos Bancos - 2025", fontsize=15)
fig.tight_layout()
fig.savefig(
    PASTA_GRAFICOS / "06_rentabilidade_roe_roa.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)



# 4. FUNÇÃO AUXILIAR PARA GRÁFICOS DE LINHA DOS ÍNDICES


def afastar_rotulos(valores, distancia_minima):
    """Afasta verticalmente rótulos que ficariam um em cima do outro."""
    nomes = sorted(valores, key=valores.get)
    pos = {n: valores[n] for n in nomes}
    for _ in range(100):
        mexeu = False
        for a, b in zip(nomes, nomes[1:]):
            falta = distancia_minima - (pos[b] - pos[a])
            if falta > 1e-9:
                pos[a] -= falta / 2
                pos[b] += falta / 2
                mexeu = True
        if not mexeu:
            break
    return pos


def grafico_linhas_indice(coluna, titulo, ylabel, arquivo):
    fig, ax = plt.subplots()

    finais = {}
    for banco in bancos:
        d = indicadores[indicadores["Banco"] == banco]
        ax.plot(
            d["Periodo"],
            d[coluna],
            marker="o",
            linewidth=2,
            color=CORES[banco],
            label=banco,
        )
        finais[banco] = d[coluna].iloc[-1]

    # valor final ao lado do último ponto, sem sobreposição
    ymin, ymax = ax.get_ylim()
    posicoes = afastar_rotulos(finais, (ymax - ymin) * 0.045)
    for banco, valor in finais.items():
        ax.annotate(
            f"{valor:.1f}%".replace(".", ","),
            xy=(3, valor),
            xytext=(3.12, posicoes[banco]),
            va="center",
            fontsize=10,
            color=CORES[banco],
            fontweight="bold",
            arrowprops=dict(arrowstyle="-", lw=0.7, color=CORES[banco]),
        )

    ax.set_title(titulo)
    ax.set_xlabel("Período")
    ax.set_ylabel(ylabel)
    ax.set_xticks(PERIODOS)
    ax.set_xticklabels(ROTULOS_PERIODOS)
    ax.set_xlim(-0.2, 3.4)
    ax.legend(title="Instituição")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / arquivo, dpi=300, bbox_inches="tight")
    plt.close(fig)


# GRÁFICO 7 - quanto do ativo está em carteira de crédito
grafico_linhas_indice(
    "Indice Carteira de Credito (%)",
    "Carteira de Crédito como % do Ativo Total - 2025",
    "Carteira de crédito / Ativo total (%)",
    "07_credito_sobre_ativo.png",
)

# GRÁFICO 8 - quanto do ativo é capital próprio
grafico_linhas_indice(
    "Indice Capital Proprio (%)",
    "Patrimônio Líquido como % do Ativo Total - 2025",
    "Patrimônio líquido / Ativo total (%)",
    "08_capital_proprio_sobre_ativo.png",
)


# 5. GRÁFICO 9 - PARTICIPAÇÃO NO ATIVO TOTAL (dez/2025)
#    Participação dentro do grupo dos 4 bancos analisados


ativo_dez = dez["Ativo Total"].reindex(bancos)
participacao = (ativo_dez / ativo_dez.sum() * 100).sort_values()

fig, ax = plt.subplots(figsize=(11, 5.5))
barras = ax.barh(
    participacao.index,
    participacao.values,
    color=[CORES[b] for b in participacao.index],
)
for barra, valor, banco in zip(barras, participacao.values, participacao.index):
    ax.text(
        valor + 0.5,
        barra.get_y() + barra.get_height() / 2,
        f"{valor:.1f}%  (R$ {ativo_dez[banco] / 1_000_000_000:.2f} tri)".replace(".", ","),
        va="center",
        fontsize=11,
    )

ax.set_title("Participação de Cada Banco no Ativo Total do Grupo - Dezembro de 2025")
ax.set_xlabel("% do ativo total somado dos 4 bancos analisados")
ax.set_xlim(0, participacao.max() * 1.45)
ax.grid(axis="y", visible=False)
ax.set_axisbelow(True)

fig.tight_layout()
fig.savefig(
    PASTA_GRAFICOS / "09_participacao_ativo_total.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)



# 6. FINALIZAÇÃO


print("Arquivos gerados em:", PASTA_GRAFICOS)
for nome in (
    "06_rentabilidade_roe_roa.png",
    "07_credito_sobre_ativo.png",
    "08_capital_proprio_sobre_ativo.png",
    "09_participacao_ativo_total.png",
):
    print("-", nome)
