"""
08_gerar_sql_carga.py
Gera o arquivo sql/02_carga_dados.sql a partir dos CSVs tratados em data/processed/.

Uso (na raiz do projeto brazilian-banks-analysis):
    python scripts/08_gerar_sql_carga.py

O que o script faz:
  - lê os 3 CSVs tratados (separador ';', decimal com vírgula);
  - valida os dados (4 bancos x 4 trimestres, lucro anual = soma dos trimestres);
  - converte vírgula decimal para ponto e arredonda os índices em 2 casas;
  - escreve os INSERTs prontos para rodar no MySQL.
"""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PROCESSED = RAIZ / "data" / "processed"
SAIDA = RAIZ / "sql" / "02_carga_dados.sql"

ANO = 2025
DUAS_CASAS = Decimal("0.01")


def dec(valor) -> Decimal:
    """Converte '46,3377...' (ou número) em Decimal com 2 casas."""
    if isinstance(valor, str):
        valor = valor.strip().replace(".", "").replace(",", ".") if "," in valor else valor.strip()
    return Decimal(str(valor)).quantize(DUAS_CASAS, rounding=ROUND_HALF_UP)


def inteiro(valor) -> int:
    return int(valor)


def texto_sql(valor: str) -> str:
    return "'" + valor.replace("'", "''") + "'"


def ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED / nome, sep=";", encoding="utf-8-sig", dtype=str)


def main() -> None:
    consolidado = ler("bancos_consolidados_2025.csv")
    indicadores = ler("indicadores_financeiros_2025.csv")
    comparativo = ler("comparativo_anual_2025.csv")

    # ---------- validações ----------
    assert len(consolidado) == 16, "esperava 16 linhas (4 bancos x 4 trimestres)"
    assert len(indicadores) == 16
    assert len(comparativo) == 4
    assert consolidado.isna().sum().sum() == 0, "há valores nulos no consolidado"

    # Código IF.data de cada banco (vem do arquivo consolidado)
    codigos = (
        consolidado[["Banco", "Código"]]
        .drop_duplicates()
        .set_index("Banco")["Código"]
        .to_dict()
    )
    assert len(codigos) == 4

    # Lucro anual deve ser a soma dos 4 lucros trimestrais
    soma_tri = (
        indicadores.assign(l=indicadores["Lucro Líquido Trimestral"].astype(int))
        .groupby("Banco")["l"]
        .sum()
    )
    for _, linha in comparativo.iterrows():
        anual = int(linha["Lucro Líquido Anual"])
        assert anual == soma_tri[linha["Banco"]], f"lucro anual não fecha: {linha['Banco']}"

    #  geração do SQL 
    sql = []
    sql.append("-- PROJETO: ANALISE FINANCEIRA DOS BANCOS")
    sql.append("-- ARQUIVO: 02_carga_dados.sql  (GERADO por scripts/08_gerar_sql_carga.py)")
    sql.append("-- Carga dos dados tratados nas tabelas criadas em 01_modelagem_banco.sql")
    sql.append("-- Valores monetarios em R$ mil (IF.data / Banco Central)")
    sql.append("")
    sql.append("USE bancos_brasileiros;")
    sql.append("")
    sql.append("1. LIMPAR AS TABELAS DE DADOS (filhas primeiro)")
    sql.append("DELETE FROM comparativo_anual;")
    sql.append("DELETE FROM indicadores_financeiros;")
    sql.append("")

    # bancos
    sql.append("-- 2. BANCOS (INSERT IGNORE: nao duplica se o 01 ja inseriu)")
    sql.append("INSERT IGNORE INTO bancos (nome_banco, codigo_ifdata)")
    sql.append("VALUES")
    linhas = [f"    ({texto_sql(b)}, {texto_sql(str(c))})" for b, c in sorted(codigos.items())]
    sql.append(",\n".join(linhas) + ";")
    sql.append("")

    # indicadores
    sql.append("-- 3. INDICADORES FINANCEIROS TRIMESTRAIS (16 linhas)")
    sql.append("INSERT INTO indicadores_financeiros (")
    sql.append("    id_banco, periodo, ativo_total, carteira_credito, titulos_valores_mobiliarios,")
    sql.append("    patrimonio_liquido, captacoes, lucro_liquido_trimestral,")
    sql.append("    indice_carteira_credito, indice_titulos, indice_capital_proprio, indice_captacoes")
    sql.append(")")
    sql.append("VALUES")
    linhas = []
    for _, r in indicadores.sort_values(["Banco", "Periodo"]).iterrows():
        cod = codigos[r["Banco"]]
        linhas.append(
            "    ("
            f"(SELECT id_banco FROM bancos WHERE codigo_ifdata = {texto_sql(str(cod))}), "
            f"{texto_sql(r['Periodo'])}, "
            f"{inteiro(r['Ativo Total'])}, "
            f"{inteiro(r['Carteira de Crédito'])}, "
            f"{inteiro(r['Títulos e Valores Mobiliários'])}, "
            f"{inteiro(r['Patrimônio Líquido'])}, "
            f"{inteiro(r['Captações'])}, "
            f"{inteiro(r['Lucro Líquido Trimestral'])}, "
            f"{dec(r['Indice Carteira de Credito (%)'])}, "
            f"{dec(r['Indice Titulos (%)'])}, "
            f"{dec(r['Indice Capital Proprio (%)'])}, "
            f"{dec(r['Indice Captacoes (%)'])}"
            f")  -- {r['Banco']} {r['Periodo']}"
        )
    # comentário no fim da linha não pode ficar depois da vírgula separadora:
    corpo = []
    for i, l in enumerate(linhas):
        valores, comentario = l.split("  -- ")
        sep = "," if i < len(linhas) - 1 else ";"
        corpo.append(f"{valores}{sep}  -- {comentario}")
    sql.append("\n".join(corpo))
    sql.append("")

    # comparativo anual
    sql.append(f"-- 4. COMPARATIVO ANUAL {ANO} (4 linhas)")
    sql.append("-- Crescimento = dez/2025 em relacao a mar/2025 (variacao ao longo de 2025).")
    sql.append("-- Lucro anual = soma dos 4 lucros trimestrais.")
    sql.append("INSERT INTO comparativo_anual (")
    sql.append("    id_banco, ano, crescimento_ativo_total, crescimento_carteira_credito,")
    sql.append("    crescimento_titulos, crescimento_patrimonio_liquido, crescimento_captacoes,")
    sql.append("    lucro_liquido_anual")
    sql.append(")")
    sql.append("VALUES")
    linhas = []
    for _, r in comparativo.sort_values("Banco").iterrows():
        cod = codigos[r["Banco"]]
        linhas.append(
            "    ("
            f"(SELECT id_banco FROM bancos WHERE codigo_ifdata = {texto_sql(str(cod))}), "
            f"{ANO}, "
            f"{dec(r['Crescimento Ativo Total (%)'])}, "
            f"{dec(r['Crescimento Carteira de Crédito (%)'])}, "
            f"{dec(r['Crescimento Títulos e Valores Mobiliários (%)'])}, "
            f"{dec(r['Crescimento Patrimônio Líquido (%)'])}, "
            f"{dec(r['Crescimento Captações (%)'])}, "
            f"{inteiro(r['Lucro Líquido Anual'])}"
            f")  -- {r['Banco']}"
        )
    corpo = []
    for i, l in enumerate(linhas):
        valores, comentario = l.split("  -- ")
        sep = "," if i < len(linhas) - 1 else ";"
        corpo.append(f"{valores}{sep}  -- {comentario}")
    sql.append("\n".join(corpo))
    sql.append("")

    sql.append("-- 5. CONFERENCIA RAPIDA")
    sql.append("SELECT 'bancos' AS tabela, COUNT(*) AS linhas FROM bancos")
    sql.append("UNION ALL SELECT 'indicadores_financeiros', COUNT(*) FROM indicadores_financeiros")
    sql.append("UNION ALL SELECT 'comparativo_anual', COUNT(*) FROM comparativo_anual;")
    sql.append("")

    SAIDA.write_text("\n".join(sql), encoding="utf-8")
    print(f"OK: {SAIDA.relative_to(RAIZ)} gerado.")


if __name__ == "__main__":
    main()