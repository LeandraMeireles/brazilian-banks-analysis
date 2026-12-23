# Análise Financeira dos Bancos Brasileiros — 2025

Comparação de **Itaú Unibanco, Banco do Brasil, Bradesco e Santander Brasil** ao longo de 2025, com dados públicos do Banco Central do Brasil. O projeto cobre o caminho completo de dados: coleta, tratamento em Python, banco de dados MySQL e visualizações.

---

## Introdução

Os grandes bancos têm um peso enorme no crédito do país, mas olhar só para o tamanho de cada um diz pouco. Dois bancos podem ter ativos parecidos e resultados bem diferentes, ou crescer em ritmos opostos no mesmo ano.

Este projeto usa os balanços trimestrais de 2025 (março, junho, setembro e dezembro) para responder, com números, perguntas simples sobre esses quatro bancos: quem é maior, quem cresceu mais, quem lucrou mais e quem rende mais sobre o capital que tem.

A análise é **descritiva**. Ela mostra *o que* os números indicam, mas não explica *por que* aconteceram, e não é uma avaliação completa de segurança, eficiência ou recomendação de investimento.

## Perguntas que o projeto responde

1. Qual banco é o maior e como o tamanho evoluiu em 2025?
2. Quanto cada banco tem de participação no total dos quatro?
3. Como evoluiu a carteira de crédito de cada um?
4. Qual parte do ativo está em crédito, e isso mudou ao longo do ano?
5. De que é composto o ativo de cada banco?
6. Quanto cada banco lucrou, e o lucro foi estável de um trimestre para o outro?
7. Qual banco rende mais sobre o patrimônio e sobre o ativo (ROE e ROA)?
8. Quanto do ativo é capital próprio?
9. Quem mais cresceu em 2025, e em quais indicadores?

## Resumo dos resultados

| Indicador | Resultado |
|---|---|
| Maior ativo total (dez/2025) | **Itaú Unibanco**, R$ 2,74 tri |
| Maior lucro líquido em 2025 | **Itaú Unibanco**, R$ 46,31 bi |
| Maior crescimento do ativo (dez vs mar) | **Bradesco**, +13,98% |
| Maior retorno sobre o patrimônio (ROE simplificado) | **Itaú Unibanco**, 22,6% |
| Maior participação de títulos no ativo | **Banco do Brasil**, 29,6% |
| Maior oscilação de lucro entre trimestres | **Banco do Brasil** |

---

## Fonte dos dados

- **Banco Central do Brasil, IF.data** (https://www3.bcb.gov.br/ifdata/)
- Relatório **Resumo**, tipo de instituição **Conglomerados Financeiros e Instituições Independentes**
- Datas-base: 03/2025, 06/2025, 09/2025 e 12/2025
- Valores monetários em **R$ mil**, segundo a tela do IF.data

Detalhes da coleta, incluindo a tentativa via API OData que não funcionou, estão em [`docs/notas_coleta.md`](docs/notas_coleta.md).

## Ferramentas

| Etapa | Ferramenta |
|---|---|
| Tratamento e análise | Python (pandas, numpy) |
| Gráficos | matplotlib |
| Banco de dados | MySQL |
| Ambiente | VS Code (extensão SQLTools) |

## Estrutura do projeto

```
brazilian-banks-analysis/
├── data/
│   ├── raw/manual/          # CSVs originais do IF.data, sem alterações
│   └── processed/           # bases tratadas (consolidada, indicadores, comparativo)
├── docs/
│   └── notas_coleta.md      # detalhes da coleta e características dos dados
├── reports/figures/         # gráficos gerados (PNG)
├── scripts/                 # etapas em Python, numeradas na ordem de uso
├── sql/                     # criação do banco, carga e consultas
└── requirements.txt
```

## Como reproduzir

**1. Preparar o ambiente (Windows, PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**2. Rodar os scripts na ordem**

| Script | O que faz |
|---|---|
| `scripts/02_inspecionar_csv.py` | Verifica a qualidade do CSV: colunas, tipos, valores não informados, linhas de totais |
| `scripts/04_comparar_trimestres_2025.py` | Compara os 4 trimestres e confirma como o lucro é acumulado |
| `scripts/05_tratar_dados.py` | Consolida os 4 arquivos em `bancos_consolidados_2025.csv` |
| `scripts/06_analise_exploratoria.py` | Calcula indicadores e crescimento (`indicadores_financeiros_2025.csv`, `comparativo_anual_2025.csv`) |
| `scripts/07_visualizacoes.py` | Gráficos 01 a 05 |
| `scripts/09_graficos_adicionais.py` | Gráficos 06 a 09 |
| `scripts/08_gerar_sql_carga.py` | Gera `sql/02_carga_dados.sql` a partir dos CSVs tratados |

**3. Criar e carregar o banco de dados**

Com o MySQL ligado e a conexão ativa no SQLTools, execute os arquivos em `sql/` nesta ordem:

1. `01_modelagem_banco.sql`: cria o banco `bancos_brasileiros` e as tabelas
2. `02_carga_dados.sql`: carrega os dados tratados (pode ser executado mais de uma vez)
3. `03_consultas_analiticas.sql`: validações da carga, consultas de análise e a view `vw_painel_bancos`


## Banco de dados

O banco `bancos_brasileiros` tem três tabelas e uma view:

| Objeto | Conteúdo | Linhas |
|---|---|---|
| `bancos` | Cadastro dos 4 bancos e código no IF.data | 4 |
| `indicadores_financeiros` | Dados trimestrais de cada banco (ativo, crédito, títulos, patrimônio, captações, lucro e índices) | 16 |
| `comparativo_anual` | Crescimento dos indicadores e lucro anual de 2025 | 4 |
| `vw_painel_bancos` (view) | Junção das tabelas com nome do banco e trimestre legível, pronta para ferramentas de BI | 16 |

As tabelas se relacionam por `id_banco`. A combinação banco + período é única, o que impede duplicidade de registros. O script `03_consultas_analiticas.sql` confere, entre outras coisas, que cada banco tem 4 trimestres e que o lucro anual é igual à soma dos lucros trimestrais.

---

## Metodologia

### 1. Inspeção dos dados

Leitura inicial dos CSVs para entender a estrutura: colunas e tipos, identificação dos bancos, valores não informados ("NI"), linhas de totais por segmento e consistência contábil (Ativo Total = Passivo Exigível + Patrimônio Líquido).

### 2. Tratamento e consolidação

- Remoção das 40 linhas de totais por segmento, que não são instituições
- Seleção dos quatro bancos pelo código do IF.data
- Conversão dos indicadores para tipos numéricos
- Cálculo do **lucro líquido trimestral**: o IF.data acumula o lucro por semestre (junho = 1T + 2T; dezembro = 3T + 4T), então o 2T e o 4T são obtidos por diferença
- Exportação da base consolidada: **16 registros** (4 bancos × 4 datas-base)

### 3. Indicadores calculados

| Indicador | Cálculo |
|---|---|
| Carteira de crédito / ativo | Carteira de Crédito ÷ Ativo Total × 100 |
| Títulos / ativo | Títulos e Valores Mobiliários ÷ Ativo Total × 100 |
| Capital próprio / ativo | Patrimônio Líquido ÷ Ativo Total × 100 |
| Captações / passivo | Captações ÷ Passivo Exigível × 100 |
| Crescimento | Variação percentual entre **março e dezembro de 2025** |
| Lucro anual | Soma dos quatro lucros trimestrais |
| **ROE simplificado** | Lucro anual ÷ Patrimônio Líquido de dezembro × 100 |
| **ROA simplificado** | Lucro anual ÷ Ativo Total de dezembro × 100 |

---

## Resultados

Os valores originais estão em R$ mil. Nos gráficos e nos textos abaixo eles foram convertidos para bilhões (bi) ou trilhões (tri).

### 1. Qual banco é o maior e como o tamanho evoluiu?

![Evolução do ativo total](reports/figures/01_evolucao_ativo_total.png)

O **Itaú** tem o maior ativo em todos os trimestres e fechou dezembro com R$ 2,74 tri. O **Banco do Brasil** vem em segundo (R$ 2,45 tri), mas teve um ano irregular: chegou a R$ 2,54 tri em setembro e recuou 3,3% no último trimestre. O **Bradesco** foi o que mais cresceu (+14,0% entre março e dezembro) e chegou a R$ 1,94 tri. O **Santander** é o menor, com R$ 1,28 tri e crescimento de 2,2%.

### 2. Qual o peso de cada banco no total dos quatro?

![Participação no ativo total](reports/figures/09_participacao_ativo_total.png)

Somados, os quatro bancos têm R$ 8,42 tri em ativos. O Itaú concentra **32,6%**, o Banco do Brasil **29,2%**, o Bradesco **23,0%** e o Santander **15,2%**. Essa participação é calculada apenas dentro do grupo analisado, e não sobre o sistema financeiro inteiro.

### 3. Como evoluiu a carteira de crédito?

![Evolução da carteira de crédito](reports/figures/02_carteira_credito.png)

Em dezembro, o Itaú tinha a maior carteira (R$ 1,19 tri), seguido do Banco do Brasil (R$ 1,12 tri), Bradesco (R$ 887 bi) e Santander (R$ 543 bi). O Itaú **ultrapassou o Banco do Brasil em setembro**. No ano, o crédito cresceu 9,4% no Bradesco, 7,9% no Itaú e 3,6% no Santander, e ficou praticamente parado no Banco do Brasil (−0,5%).

### 4. Quanto do ativo vira crédito, e isso mudou?

![Carteira de crédito como percentual do ativo](reports/figures/07_credito_sobre_ativo.png)

Em dezembro, o crédito representava 45,7% do ativo no Bradesco, 45,5% no Banco do Brasil, 43,4% no Itaú e 42,4% no Santander. O Bradesco é um caso interessante: o crédito cresceu 9,4%, mas a participação **caiu** de 47,6% para 45,7%, porque o ativo total cresceu mais rápido (14,0%). *Nota: o eixo do gráfico não começa em zero, e as variações são de poucos pontos percentuais.*

### 5. De que é composto o ativo?

![Composição do ativo](reports/figures/05_composicao_ativos.png)

A carteira de crédito ocupa entre 42% e 46% do ativo nos quatro bancos. A diferença está nos **títulos e valores mobiliários**: no Banco do Brasil eles chegam a 29,6% do ativo, contra algo entre 19% e 23% nos demais. Em contrapartida, "outros ativos" pesam cerca de 25% no Banco do Brasil e entre 34% e 35% nos outros três.

### 6. Quanto cada banco lucrou e como o lucro oscilou?

![Lucro líquido trimestral](reports/figures/03_lucro_liquido_trimestral.png)

| Banco | Lucro 2025 | 1T | 2T | 3T | 4T |
|---|---|---|---|---|---|
| Itaú Unibanco | **R$ 46,31 bi** | 10,85 | 11,44 | 11,96 | 12,06 |
| Bradesco | R$ 25,03 bi | 5,93 | 6,04 | 6,38 | 6,68 |
| Banco do Brasil | R$ 18,61 bi | 6,94 | 3,21 | 3,10 | 5,36 |
| Santander Brasil | R$ 15,77 bi | 3,87 | 3,60 | 4,11 | 4,20 |

*(trimestres em R$ bilhões)*

O lucro do **Itaú** subiu a cada trimestre, e o do **Bradesco** também. O **Santander** ficou estável. O **Banco do Brasil** teve a maior oscilação: o lucro do 2º e do 3º trimestre foi menos da metade do 1º, e voltou a subir no 4º. Os dados coletados não permitem afirmar a causa dessa queda.

### 7. Quem rende mais sobre o patrimônio e sobre o ativo?

![ROE e ROA simplificados](reports/figures/06_rentabilidade_roe_roa.png)

| Banco | ROE | ROA |
|---|---|---|
| Itaú Unibanco | **22,6%** | **1,69%** |
| Santander Brasil | 16,4% | 1,23% |
| Bradesco | 13,7% | 1,29% |
| Banco do Brasil | 10,0% | 0,76% |

O Itaú lidera nas duas medidas e o Banco do Brasil fica por último. Note que o Santander tem ROE maior que o Bradesco, mas ROA menor. Isso acontece porque o Bradesco tem mais patrimônio em relação ao ativo (veja a pergunta seguinte): o mesmo lucro é dividido por um patrimônio maior, o que reduz o ROE.

### 8. Quanto do ativo é capital próprio?

![Patrimônio líquido como percentual do ativo](reports/figures/08_capital_proprio_sobre_ativo.png)

O **Bradesco** tem a maior proporção de patrimônio líquido durante todo o ano (de 10,3% para 9,4%). Em dezembro, os outros três ficaram praticamente iguais, entre 7,5% e 7,6%. O Itaú passou de 8,0% para 7,5% e o Banco do Brasil subiu de 7,3% para 7,6%. *Nota: é a razão simples entre patrimônio líquido e ativo, e não o índice de Basileia usado pelos reguladores.*

### 9. Quem mais cresceu em 2025?

![Crescimento dos indicadores](reports/figures/04_crescimento_indicadores.png)

O crescimento compara **dezembro com março de 2025** (nove meses), e não 2025 com 2024.

| Indicador | Banco do Brasil | Bradesco | Itaú | Santander |
|---|---|---|---|---|
| Ativo total | +1,4% | **+14,0%** | +8,2% | +2,2% |
| Carteira de crédito | −0,5% | **+9,4%** | +7,9% | +3,6% |
| Títulos e valores mobiliários | **+39,6%** | +25,9% | −0,8% | +5,7% |
| Patrimônio líquido | +5,6% | +4,7% | +1,4% | **+5,6%** |
| Captações | +0,2% | **+16,1%** | +10,0% | −0,4% |

O **Bradesco** lidera em ativo, crédito e captações. O **Banco do Brasil** direcionou o crescimento para títulos (de R$ 521 bi para R$ 727 bi) enquanto o crédito ficou estável. O patrimônio do Itaú cresceu só 1,4%, com queda no último trimestre.

---

## Principais conclusões

- O **Itaú** é o maior em ativo e crédito, tem o maior lucro e a maior rentabilidade (ROE de 22,6%), com lucro crescente a cada trimestre.
- O **Bradesco** foi o banco que mais se expandiu: lidera o crescimento do ativo (+14,0%), do crédito (+9,4%) e das captações (+16,1%). Mantém a maior proporção de capital próprio.
- O **Banco do Brasil** é o segundo em tamanho, mas teve o crédito parado, o lucro mais irregular e a menor rentabilidade (ROE de 10,0%). Sua carteira se diferencia pelo peso dos títulos.
- O **Santander** é o menor, com crescimento moderado e lucro estável, e uma rentabilidade sobre patrimônio acima da do Bradesco e do Banco do Brasil.

## Limitações

- O período é apenas **2025**: não há comparação com anos anteriores. O "crescimento" mede dezembro contra março, e não ano contra ano.
- A análise cobre **quatro bancos** e não representa o sistema financeiro como um todo.
- Os resultados são **descritivos**. Não há dados sobre inadimplência, provisões, taxas de juros ou capital regulatório, então não é possível explicar as causas das variações.
- **ROE e ROA são simplificados**: usam o saldo de dezembro, e não a média do período.
- O lucro trimestral do 2º e do 4º trimestre é obtido por **diferença** a partir do lucro acumulado.
- Os valores seguem a contabilidade do Cosif e podem diferir levemente dos resultados divulgados pelos próprios bancos (cerca de 1% a 3%).
- A análise usa **conglomerado financeiro**, que não é o mesmo que conglomerado prudencial.

## Sobre este projeto

Este é o meu primeiro projeto de análise de dados. Fiz para praticar o processo completo:
coletar dados reais, tratá-los com Python, organizá-los em um banco de dados SQL e
visualizá-los em gráficos. Ainda tenho muito a aprender, e o projeto reflete isso. Ele tem limitações (listadas
acima) 

## Habilidades adquiridas

- **Coleta de dados públicos:** obtive os relatórios do IF.data (Banco Central) e documentei a fonte, a tentativa via API OData e as limitações.
- **Qualidade de dados:** verifiquei valores não informados, duplicidades, linhas de totais e consistência contábil.
- **Python e pandas:** limpei, converti e consolidei os arquivos trimestrais em bases prontas para análise.
- **Indicadores financeiros:** calculei crescimento, composição do ativo, ROE e ROA simplificados, entendendo que o lucro no IF.data é acumulado por semestre.
- **Visualização de dados:** criei gráficos comparativos com matplotlib.
- **SQL e MySQL:** modelei tabelas relacionadas, gerei a carga com Python e escrevi consultas com JOIN, funções de janela (RANK, LAG) e uma view.
- **Comunicação de resultados:** organizei perguntas, conclusões e limitações, separando o que os dados mostram do que não permitem afirmar.

---

*Fonte dos dados: Banco Central do Brasil, IF.data.*
