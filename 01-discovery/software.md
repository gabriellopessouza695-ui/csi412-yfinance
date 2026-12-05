# 3.1 O que é o software

> Responsável: Arthur. Rascunho inicial; conferir e completar.

## Visão geral

| Item | Resposta |
| --- | --- |
| Problema que resolve | Acesso gratuito a dados do mercado financeiro do Yahoo Finance em Python, sem API oficial (o Yahoo encerrou a sua em 2017) |
| Público-alvo | Estudantes, analistas, pesquisadores, desenvolvedores de ferramentas financeiras |
| Principais usuários | Quem faz análise de dados financeiros, backtesting de estratégias e pesquisa acadêmica |
| Principais funcionalidades | Histórico de preços (`Ticker.history`), download de vários ativos (`download`), informações e balanços (`Ticker.info`, `financials`), dividendos e splits, screener (`EquityQuery`, `screen`), setores e indústrias (`Sector`, `Industry`), dados em tempo real (`WebSocket`) |
| Tecnologias | Python, pandas, numpy, curl_cffi, peewee (cache), BeautifulSoup |
| Licença | Apache 2.0 |
| Versão analisada | 1.8.0 |

## Personas

**Persona 1: Ana, analista de investimentos**
- Usa Python no dia a dia e acompanha uma carteira de ações.
- **JTBD:** quando preciso comparar o desempenho de várias ações, quero baixar o histórico delas de uma vez, para analisar sem copiar dados à mão.

**Persona 2: Lucas, estudante de ciência da computação**
- Faz projetos de aprendizado de máquina com séries temporais.
- **JTBD:** quando estou montando um modelo de previsão, quero dados gratuitos e fáceis de carregar num DataFrame, para focar no modelo e não na coleta.

> Para não "inventar usuários": ligar cada persona a evidências reais, como as próprias issues (#2614, usuário baixando 100 tickers; #2486, usuário montando cache) ou o uso em cursos e tutoriais.
