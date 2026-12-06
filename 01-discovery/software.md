# 3.1 O que é o software

> Responsável: Arthur.

## Visão geral

| Item | Resposta |
| --- | --- |
| Problema que resolve | Acesso gratuito a dados do mercado financeiro do Yahoo Finance em Python, sem API oficial (o Yahoo encerrou a sua em 2017) |
| Natureza do projeto | Projeto independente, não oficial do Yahoo: o [README](https://github.com/ranaroussi/yfinance/blob/main/README.md) (linhas 22 a 24) avisa que não é afiliado ao Yahoo, que serve para pesquisa e educação e que o usuário deve respeitar os termos de uso do Yahoo |
| Público-alvo | Estudantes, pesquisadores, analistas e investidores, cientistas de dados que usam pandas e desenvolvedores de ferramentas financeiras |
| Principais usuários | Quem faz análise de dados financeiros, backtesting de estratégias e pesquisa acadêmica |
| Principais funcionalidades | Histórico de preços (`Ticker.history`), download de vários ativos (`download`), informações e balanços (`Ticker.info`, `financials`), dividendos e splits, screener (`EquityQuery`, `screen`), setores e indústrias (`Sector`, `Industry`), dados em tempo real (`WebSocket`), opções (`Ticker.options`, `option_chain`), notícias (`Ticker.news`) e dados de fundos e ETFs (`Ticker.funds_data`) |
| Tecnologias | Python; pandas (DataFrames); numpy; curl_cffi (requisições HTTP como um navegador); peewee (cache); BeautifulSoup e lxml (leitura de HTML); pytest (testes). Dependências declaradas no `pyproject.toml` |
| Licença | Apache 2.0, que permite usar, modificar e distribuir o código, mantendo o aviso de licença |
| Versão analisada | 1.8.0, lançada em 03/11/2026 ([PyPI](https://pypi.org/project/yfinance/1.8.0/)) |

## Personas

**Persona 1: Ana, analista de investimentos**
- Usa Python no dia a dia e acompanha uma carteira de ações.
- **JTBD:** quando preciso comparar o desempenho de várias ações, quero baixar o histórico delas de uma vez, para analisar sem copiar dados à mão.
- **Evidência:** a issue [#2614](https://github.com/ranaroussi/yfinance/issues/2614), de um usuário baixando 100 tickers de uma vez com `yf.download()`.

**Persona 2: Lucas, estudante de ciência da computação**
- Faz projetos de aprendizado de máquina com séries temporais.
- **JTBD:** quando estou montando um modelo de previsão, quero dados gratuitos e fáceis de carregar num DataFrame, para focar no modelo e não na coleta.
- **Evidência:** o próprio [README](https://github.com/ranaroussi/yfinance/blob/main/README.md) (linhas 22 a 24) diz que a biblioteca é "intended for research and educational purposes".
