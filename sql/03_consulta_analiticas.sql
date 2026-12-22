-- PROJETO: ANALISE FINANCEIRA DOS BANCOS
-- ARQUIVO: 03_consultas_analiticas.sql
-- Validacao da carga + consultas de analise + view para o Power BI
-- Valores monetarios em R$ mil (IF.data / Banco Central)

USE bancos_brasileiros;


-- PARTE A - VALIDACAO DA CARGA

-- A1. Cada banco deve ter exatamente 4 trimestres (resultado esperado: 4 linhas com qtd = 4)
SELECT b.nome_banco, COUNT(*) AS qtd_trimestres
FROM indicadores_financeiros i
JOIN bancos b ON b.id_banco = i.id_banco
GROUP BY b.nome_banco
ORDER BY b.nome_banco;

-- A2. Lucro anual deve ser igual a soma dos 4 lucros trimestrais
--     (resultado esperado: coluna diferenca = 0 em todas as linhas)
SELECT b.nome_banco,
       c.lucro_liquido_anual,
       SUM(i.lucro_liquido_trimestral)                         AS soma_trimestres,
       c.lucro_liquido_anual - SUM(i.lucro_liquido_trimestral) AS diferenca
FROM comparativo_anual c
JOIN bancos b                    ON b.id_banco = c.id_banco
JOIN indicadores_financeiros i   ON i.id_banco = c.id_banco
                                AND LEFT(i.periodo, 4) = c.ano
GROUP BY b.nome_banco, c.lucro_liquido_anual
ORDER BY b.nome_banco;

-- A3. Nenhum valor monetario negativo ou zerado (resultado esperado: 0 linhas)
SELECT *
FROM indicadores_financeiros
WHERE ativo_total <= 0 OR carteira_credito <= 0 OR patrimonio_liquido <= 0;



-- PARTE B - CONSULTAS DE ANALISE

-- B1. Ranking por Ativo Total em dez/2025 (em R$ bilhoes)
SELECT RANK() OVER (ORDER BY i.ativo_total DESC)  AS posicao,
       b.nome_banco,
       ROUND(i.ativo_total / 1000000, 1)          AS ativo_total_bi,
       ROUND(i.carteira_credito / 1000000, 1)     AS carteira_credito_bi,
       ROUND(i.patrimonio_liquido / 1000000, 1)   AS patrimonio_liquido_bi
FROM indicadores_financeiros i
JOIN bancos b ON b.id_banco = i.id_banco
WHERE i.periodo = '202512'
ORDER BY posicao;

-- B2. Lucro liquido anual 2025 e ROE simplificado
--     ROE simplificado = lucro anual / patrimonio liquido de dez/2025
--     (usa o PL do fim do periodo, nao o PL medio)
SELECT b.nome_banco,
       ROUND(c.lucro_liquido_anual / 1000000, 2)                        AS lucro_anual_bi,
       ROUND(c.lucro_liquido_anual / i.patrimonio_liquido * 100, 2)     AS roe_simplificado_pct
FROM comparativo_anual c
JOIN bancos b                  ON b.id_banco = c.id_banco
JOIN indicadores_financeiros i ON i.id_banco = c.id_banco
                              AND i.periodo = CONCAT(c.ano, '12')
WHERE c.ano = 2025
ORDER BY c.lucro_liquido_anual DESC;

-- B3. Lucro liquido trimestral lado a lado (R$ bilhoes)
SELECT b.nome_banco,
       ROUND(SUM(CASE WHEN i.periodo = '202503' THEN i.lucro_liquido_trimestral END) / 1000000, 2) AS `1T25`,
       ROUND(SUM(CASE WHEN i.periodo = '202506' THEN i.lucro_liquido_trimestral END) / 1000000, 2) AS `2T25`,
       ROUND(SUM(CASE WHEN i.periodo = '202509' THEN i.lucro_liquido_trimestral END) / 1000000, 2) AS `3T25`,
       ROUND(SUM(CASE WHEN i.periodo = '202512' THEN i.lucro_liquido_trimestral END) / 1000000, 2) AS `4T25`
FROM indicadores_financeiros i
JOIN bancos b ON b.id_banco = i.id_banco
GROUP BY b.nome_banco
ORDER BY b.nome_banco;

-- B4. Variacao do Ativo Total de um trimestre para o outro (%)
SELECT b.nome_banco,
       i.periodo,
       i.ativo_total,
       ROUND(
           (i.ativo_total / LAG(i.ativo_total) OVER (PARTITION BY i.id_banco ORDER BY i.periodo) - 1) * 100,
           2
       ) AS variacao_tri_pct
FROM indicadores_financeiros i
JOIN bancos b ON b.id_banco = i.id_banco
ORDER BY b.nome_banco, i.periodo;

-- B5. Comparativo de crescimento em 2025 (dez/2025 contra mar/2025)
SELECT b.nome_banco,
       c.crescimento_ativo_total        AS ativo_pct,
       c.crescimento_carteira_credito   AS credito_pct,
       c.crescimento_titulos            AS titulos_pct,
       c.crescimento_patrimonio_liquido AS pl_pct,
       c.crescimento_captacoes          AS captacoes_pct
FROM comparativo_anual c
JOIN bancos b ON b.id_banco = c.id_banco
WHERE c.ano = 2025
ORDER BY c.crescimento_ativo_total DESC;


-- PARTE C - VIEW PARA O POWER BI
-- Uma tabela unica, ja com o nome do banco e o trimestre legivel

CREATE OR REPLACE VIEW vw_painel_bancos AS
SELECT b.nome_banco,
       b.codigo_ifdata,
       i.periodo,
       CAST(LEFT(i.periodo, 4) AS UNSIGNED)                         AS ano,
       CONCAT(
           CASE RIGHT(i.periodo, 2)
               WHEN '03' THEN '1T'
               WHEN '06' THEN '2T'
               WHEN '09' THEN '3T'
               WHEN '12' THEN '4T'
           END,
           '/', LEFT(i.periodo, 4)
       )                                                            AS trimestre,
       i.ativo_total,
       i.carteira_credito,
       i.titulos_valores_mobiliarios,
       i.patrimonio_liquido,
       i.captacoes,
       i.lucro_liquido_trimestral,
       i.indice_carteira_credito,
       i.indice_titulos,
       i.indice_capital_proprio,
       i.indice_captacoes
FROM indicadores_financeiros i
JOIN bancos b ON b.id_banco = i.id_banco;

SELECT * FROM vw_painel_bancos ORDER BY nome_banco, periodo;