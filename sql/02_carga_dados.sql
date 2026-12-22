-- PROJETO: ANALISE FINANCEIRA DOS BANCOS
-- ARQUIVO: 02_carga_dados.sql  (GERADO por scripts/08_gerar_sql_carga.py)
-- Carga dos dados tratados nas tabelas criadas em 01_modelagem_banco.sql
-- Valores monetarios em R$ mil (IF.data / Banco Central)

USE bancos_brasileiros;

-- 1. LIMPAR AS TABELAS DE DADOS (filhas primeiro)
DELETE FROM comparativo_anual;
DELETE FROM indicadores_financeiros;

-- 2. BANCOS (INSERT IGNORE: nao duplica se o 01 ja inseriu)
INSERT IGNORE INTO bancos (nome_banco, codigo_ifdata)
VALUES
    ('Banco do Brasil', '49906'),
    ('Bradesco', '10045'),
    ('Itaú Unibanco', '10069'),
    ('Santander Brasil', '30379');

-- 3. INDICADORES FINANCEIROS TRIMESTRAIS (16 linhas)
INSERT INTO indicadores_financeiros (
    id_banco, periodo, ativo_total, carteira_credito, titulos_valores_mobiliarios,
    patrimonio_liquido, captacoes, lucro_liquido_trimestral,
    indice_carteira_credito, indice_titulos, indice_capital_proprio, indice_captacoes
)
VALUES
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '49906'), '202503', 2421391246, 1122017903, 520728360, 175877169, 1926906235, 6941572, 46.34, 21.51, 7.26, 85.81),  -- Banco do Brasil 202503
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '49906'), '202506', 2439442943, 1127026229, 603177331, 175806660, 1936327369, 3209423, 46.20, 24.73, 7.21, 85.54),  -- Banco do Brasil 202506
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '49906'), '202509', 2538606264, 1103570994, 659102445, 179081845, 2015972025, 3100155, 43.47, 25.96, 7.05, 85.44),  -- Banco do Brasil 202509
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '49906'), '202512', 2454390684, 1116280385, 727135387, 185664450, 1931046478, 5360173, 45.48, 29.63, 7.56, 85.12),  -- Banco do Brasil 202512
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10045'), '202503', 1701659831, 810372378, 290708229, 174607449, 1318575248, 5926607, 47.62, 17.08, 10.26, 86.35),  -- Bradesco 202503
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10045'), '202506', 1770027358, 821791478, 282578309, 177439074, 1371145978, 6044431, 46.43, 15.96, 10.02, 86.10),  -- Bradesco 202506
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10045'), '202509', 1826149502, 842463316, 299048054, 179837706, 1430201829, 6384369, 46.13, 16.38, 9.85, 86.87),  -- Bradesco 202509
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10045'), '202512', 1939636826, 886881186, 365961207, 182737197, 1530963205, 6679414, 45.72, 18.87, 9.42, 87.14),  -- Bradesco 202512
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10069'), '202503', 2533620793, 1102720072, 628353261, 202131282, 1974869412, 10853321, 43.52, 24.80, 7.98, 84.70),  -- Itaú Unibanco 202503
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10069'), '202506', 2589532690, 1106979348, 640676833, 209005340, 2005037297, 11436063, 42.75, 24.74, 8.07, 84.23),  -- Itaú Unibanco 202506
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10069'), '202509', 2689456820, 1119067920, 659840783, 215321694, 2105016675, 11961715, 41.61, 24.53, 8.01, 85.08),  -- Itaú Unibanco 202509
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10069'), '202512', 2741499329, 1189781110, 623182740, 205025062, 2173092821, 12059673, 43.40, 22.73, 7.48, 85.67),  -- Itaú Unibanco 202512
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '30379'), '202503', 1253581865, 524410576, 270327834, 91356459, 985062359, 3872843, 41.83, 21.56, 7.29, 84.76),  -- Santander Brasil 202503
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '30379'), '202506', 1246892309, 519646166, 263045897, 93183880, 971911971, 3596535, 41.68, 21.10, 7.47, 84.24),  -- Santander Brasil 202506
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '30379'), '202509', 1276426350, 528719260, 271940975, 95042824, 984251575, 4106122, 41.42, 21.30, 7.45, 83.31),  -- Santander Brasil 202509
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '30379'), '202512', 1281314886, 543346288, 285708213, 96441555, 981561811, 4199005, 42.41, 22.30, 7.53, 82.84);  -- Santander Brasil 202512

-- 4. COMPARATIVO ANUAL 2025 (4 linhas)
-- Crescimento = dez/2025 em relacao a mar/2025 (variacao ao longo de 2025).
-- Lucro anual = soma dos 4 lucros trimestrais.
INSERT INTO comparativo_anual (
    id_banco, ano, crescimento_ativo_total, crescimento_carteira_credito,
    crescimento_titulos, crescimento_patrimonio_liquido, crescimento_captacoes,
    lucro_liquido_anual
)
VALUES
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '49906'), 2025, 1.36, -0.51, 39.64, 5.56, 0.21, 18611323),  -- Banco do Brasil
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10045'), 2025, 13.98, 9.44, 25.89, 4.66, 16.11, 25034821),  -- Bradesco
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '10069'), 2025, 8.20, 7.90, -0.82, 1.43, 10.04, 46310772),  -- Itaú Unibanco
    ((SELECT id_banco FROM bancos WHERE codigo_ifdata = '30379'), 2025, 2.21, 3.61, 5.69, 5.57, -0.36, 15774505);  -- Santander Brasil

-- 5. CONFERENCIA RAPIDA
SELECT 'bancos' AS tabela, COUNT(*) AS linhas FROM bancos
UNION ALL SELECT 'indicadores_financeiros', COUNT(*) FROM indicadores_financeiros
UNION ALL SELECT 'comparativo_anual', COUNT(*) FROM comparativo_anual;
