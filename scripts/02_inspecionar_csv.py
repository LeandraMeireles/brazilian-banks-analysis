
# Objetivo: importar o CSV do IF.data (Resumo) e VERIFICAR a qualidade dos dados.
# Fonte dos dados: Banco Central do Brasil, IF.data (https://www3.bcb.gov.br/ifdata/)

import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

# CONFIGURAÇÕES
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_PADRAO = RAIZ_PROJETO / "data" / "raw" / "manual" / "resumo_tipo2_202512.csv"
ARQUIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else ARQUIVO_PADRAO

# Códigos dos 4 bancos, conforme aparecem no próprio arquivo (coluna "Código").
BANCOS = {
    "10069": "Itaú Unibanco",
    "49906": "Banco do Brasil",
    "10045": "Bradesco",
    "30379": "Santander Brasil",
}

COLUNAS_NUMERICAS = [
    "Ativo Total",
    "Carteira de Crédito",
    "Títulos e Valores Mobiliários",
    "Passivo Exigível",
    "Captações",
    "Patrimônio Líquido",
    "Lucro Líquido",
    "Número de Agências",
    "Número de Postos de Atendimento",
]

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_colwidth", 60)


def converter_numero(coluna):
    """Converte texto como '2.741.499.329' em número. 'NI' (não informado) vira vazio (NaN)."""
    limpo = coluna.str.strip().replace("NI", pd.NA)
    limpo = limpo.str.replace(".", "", regex=False)  # ponto é separador de milhar
    return pd.to_numeric(limpo, errors="raise")


def titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


if not ARQUIVO.exists():
    print(f"Arquivo não encontrado: {ARQUIVO}")
    print("Confira o nome e a pasta (data/raw/manual/).")
    sys.exit(1)

# 1. IMPORTAÇÃO
titulo(f"1. IMPORTAÇÃO: {ARQUIVO.name}")

bruto = pd.read_csv(
    ARQUIVO,
    sep=";",               # o arquivo usa ponto e vírgula
    encoding="utf-8-sig",  # utf-8 com "BOM" no início
    dtype=str,             # lê tudo como texto: nenhuma conversão automática escondida
)
print(f"Linhas lidas: {len(bruto)} | Colunas lidas: {bruto.shape[1]}")

# O cabeçalho termina com ';', o que cria uma coluna fantasma sem nome.
fantasmas = [c for c in bruto.columns if c.startswith("Unnamed")]
if fantasmas:
    print(f"Colunas fantasmas (sem nome) encontradas: {fantasmas} | todas vazias? "
          f"{all(bruto[c].isna().all() for c in fantasmas)}")
    bruto = bruto.drop(columns=fantasmas)

# 2. SEPARAR INSTITUIÇÕES DO BLOCO DE RESUMO NO FINAL DO ARQUIVO
titulo("2. ESTRUTURA DO ARQUIVO")

eh_instituicao = bruto["Data"].notna()
tabela = bruto[eh_instituicao].copy()
bloco_resumo = bruto[~eh_instituicao]
print(f"Linhas de instituições (têm Data): {len(tabela)}")
print(f"Linhas SEM Data (totais por segmento/tipo, com % de participação): {len(bloco_resumo)}")
print("-> Essas linhas de total NÃO são instituições e ficam de fora da análise.")
print(f"Data(s)-base no arquivo: {sorted(tabela['Data'].unique())}")

# 3. CONVERSÃO DOS NÚMEROS
titulo("3. VALORES NÃO INFORMADOS ('NI')")

ni_por_coluna = {}
for coluna in COLUNAS_NUMERICAS:
    ni_por_coluna[coluna] = int((tabela[coluna].str.strip() == "NI").sum())
    tabela[coluna] = converter_numero(tabela[coluna])
print(pd.Series(ni_por_coluna, name="Linhas com NI").to_string())
print(f"\nInstituições com Ativo Total preenchido: {tabela['Ativo Total'].notna().sum()} de {len(tabela)}")

# 4. DUPLICIDADES

titulo("4. DUPLICIDADES")
dup_codigo = tabela["Código"].duplicated(keep=False).sum()
print(f"Linhas com Código repetido: {dup_codigo}")
print(f"Linhas totalmente duplicadas: {tabela.duplicated().sum()}")

# 5. OS 4 BANCOS DO PROJETO
titulo("5. OS 4 BANCOS")

achados = tabela[tabela["Código"].isin(BANCOS)].copy()
faltando = [cod for cod in BANCOS if cod not in set(achados["Código"])]
print(f"Bancos encontrados: {len(achados)} de {len(BANCOS)}")
if faltando:
    print(f"ATENÇÃO, códigos não encontrados: {faltando}")

achados["Banco"] = achados["Código"].map(BANCOS)
colunas_mostrar = ["Banco", "Instituição", "Código", "TD", "Data", "Ativo Total",
                   "Passivo Exigível", "Patrimônio Líquido", "Lucro Líquido"]
print(achados[colunas_mostrar].to_string(index=False))

# 6. TESTE CONTÁBIL: Ativo = Passivo Exigível + Patrimônio Líquido
titulo("6. TESTE CONTÁBIL: Ativo Total - (Passivo Exigível + Patrimônio Líquido)")
achados["Diferença"] = (
    achados["Ativo Total"] - achados["Passivo Exigível"] - achados["Patrimônio Líquido"]
)
print(achados[["Banco", "Diferença"]].to_string(index=False))
print("Resultado 0 = as contas fecham (o ativo é financiado por passivo + patrimônio).")

# 7. LEMBRETES SOBRE O QUE O ARQUIVO NÃO DIZ
titulo("7. PONTOS A CONFIRMAR (o arquivo não informa)")
print("a) UNIDADE dos valores: confirme na tela do IF.data (provavelmente 'R$ mil').")
print("b) LUCRO LÍQUIDO: confirme se é acumulado no ANO ou apenas no SEMESTRE.")
print("   Compare 06/2025 com 12/2025 antes de somar ou comparar períodos.")
print("\nValidação concluída.")