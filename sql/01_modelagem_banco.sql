

-- PROJETO: ANALISE FINANCEIRA DOS BANCOS
-- BANCO DE DADOS: MySQL



-- 1. CRIAR BANCO DE DADOS


USE bancos_brasileiros;



-- 2. TABELA: BANCOS
-- Cadastro das instituições financeiras

CREATE TABLE IF NOT EXISTS bancos (

    id_banco INT AUTO_INCREMENT PRIMARY KEY,

    nome_banco VARCHAR(100) NOT NULL,

    codigo_ifdata VARCHAR(20) NOT NULL UNIQUE

);


-- 3. TABELA: INDICADORES FINANCEIROS
-- Dados trimestrais de cada instituição


CREATE TABLE IF NOT EXISTS indicadores_financeiros (

    id_indicador INT AUTO_INCREMENT PRIMARY KEY,

    id_banco INT NOT NULL,

    periodo CHAR(6) NOT NULL,

    ativo_total DECIMAL(20,2) NOT NULL,

    carteira_credito DECIMAL(20,2) NOT NULL,

    titulos_valores_mobiliarios DECIMAL(20,2) NOT NULL,

    patrimonio_liquido DECIMAL(20,2) NOT NULL,

    captacoes DECIMAL(20,2) NOT NULL,

    lucro_liquido_trimestral DECIMAL(20,2) NOT NULL,

    indice_carteira_credito DECIMAL(10,2),

    indice_titulos DECIMAL(10,2),

    indice_capital_proprio DECIMAL(10,2),

    indice_captacoes DECIMAL(10,2),

    CONSTRAINT fk_indicadores_bancos
        FOREIGN KEY (id_banco)
        REFERENCES bancos(id_banco),

    CONSTRAINT uk_banco_periodo
        UNIQUE (id_banco, periodo)

);


-- 4. TABELA: COMPARATIVO ANUAL
-- Crescimento dos indicadores e lucro anual


CREATE TABLE IF NOT EXISTS comparativo_anual (

    id_comparativo INT AUTO_INCREMENT PRIMARY KEY,

    id_banco INT NOT NULL,

    ano YEAR NOT NULL,

    crescimento_ativo_total DECIMAL(10,2),

    crescimento_carteira_credito DECIMAL(10,2),

    crescimento_titulos DECIMAL(10,2),

    crescimento_patrimonio_liquido DECIMAL(10,2),

    crescimento_captacoes DECIMAL(10,2),

    lucro_liquido_anual DECIMAL(20,2),

    CONSTRAINT fk_comparativo_bancos
        FOREIGN KEY (id_banco)
        REFERENCES bancos(id_banco),

    CONSTRAINT uk_banco_ano
        UNIQUE (id_banco, ano)

);



-- 5. CADASTRAR OS QUATRO BANCOS


INSERT INTO bancos (nome_banco, codigo_ifdata)
VALUES
    ('Itaú Unibanco', '10069'),
    ('Banco do Brasil', '49906'),
    ('Bradesco', '10045'),
    ('Santander Brasil', '30379');



-- 6. CONFERIR A CRIACAO DAS TABELAS


SHOW TABLES;



-- 7. CONFERIR OS BANCOS CADASTRADOS


SELECT * FROM bancos;
