# brazilian-banks-analysis

# Notas sobre a coleta de dados

## Fonte
IF.data, Banco Central do Brasil (https://www3.bcb.gov.br/ifdata/).
Relatório: Resumo | Tipo: Conglomerados Financeiros e Instituições Independentes.

## Tentativa via API OData
Em 16/12/2026 tentei coletar os dados pela API aberta do BC
(https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata/).

- A consulta sem parâmetros (lista de relatórios) funcionou.
- As consultas com parâmetros (cadastro e valores) retornaram erro 500
  ("Erro desconhecido"), em várias datas-base e com diferentes sintaxes.
- O navegador de dados oficial do BC também falhou nas mesmas consultas.

Conclusão: o problema parecia estar no serviço, e não no meu código.

## Decisão
Os dados foram baixados manualmente em CSV pelo site do IF.data
e armazenados em `data/raw/manual/`, sem alterações.