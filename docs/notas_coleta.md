# Notas sobre a coleta de dados

## Fonte
Banco Central do Brasil, IF.data (https://www3.bcb.gov.br/ifdata/).
- Relatório: **Resumo**
- Tipo de instituição: **Conglomerados Financeiros e Instituições Independentes**
- Origem contábil dos dados, segundo o BC: Cosif.

## Arquivos
Baixados manualmente do site em 16/12/2026 e mantidos sem alterações em `data/raw/manual/`.

| Arquivo | Data-base |
|---|---|
| resumo_tipo2_202503.csv | 03/2025 |
| resumo_tipo2_202506.csv | 06/2025 |
| resumo_tipo2_202509.csv | 09/2025 |
| resumo_tipo2_202512.csv | 12/2025 |

## Bancos analisados
| Banco | Código no IF.data |
|---|---|
| Itaú Unibanco | 10069 |
| Banco do Brasil | 49906 |
| Bradesco | 10045 |
| Santander Brasil | 30379 |

## Características dos dados (observadas nos arquivos)
- CSV com separador `;`, codificação UTF-8 e ponto como separador de milhar.
- O final de cada arquivo traz 40 linhas de totais por segmento e tipo de instituição
  (com participações em %). Elas não são instituições e são removidas no tratamento.
- Algumas instituições têm "NI" (não informado) nos indicadores. Os 4 bancos têm
  todos os valores preenchidos nos 4 trimestres.
- Para os 4 bancos, Ativo Total = Passivo Exigível + Patrimônio Líquido (diferença zero,
  exceto uma diferença de 1 (R$ mil) no Banco do Brasil em 03/2025).
- **Lucro Líquido é acumulado por semestre**: março = 1T; junho = 1T + 2T;
  setembro = 3T; dezembro = 3T + 4T. Assim, o lucro anual é a soma de junho e dezembro,
  e os lucros do 2T e do 4T são obtidos por diferença.
- **Unidade**: valores monetários em R$ mil, conforme informado na tela do IF.data
  ("Valores monetários em R$ mil"). Coerente com os resultados anuais divulgados pelos
  bancos (diferenças de cerca de 1% a 3%).

## Tentativa via API OData
Em 16/12/2026 tentei coletar os dados pela API aberta do BC
(https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata/).

- A consulta sem parâmetros (lista de relatórios) funcionou.
- As consultas com parâmetros (cadastro e valores) retornaram erro 500
  ("Erro desconhecido"), em várias datas-base e com diferentes sintaxes.
- O navegador de dados oficial do BC também falhou nas mesmas consultas.

O problema parecia estar no serviço, e não no código. Por isso os dados foram baixados
em CSV pelo site do IF.data.

## Limitações da coleta
- O período analisado é apenas 2025: não há comparação com anos anteriores.
- Os valores seguem a contabilidade do Cosif e podem diferir levemente dos resultados
  divulgados pelos próprios bancos.
- Conglomerado financeiro não é o mesmo que conglomerado prudencial; a análise usa o primeiro.
