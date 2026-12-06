# 4. Requisitos do software

> Evidências conferidas no código da versão 1.8.0 (commit `2492a85`).

## Requisitos funcionais

| # | Requisito | Evidência |
| --- | --- | --- |
| RF1 | Baixar o histórico de preços de um ativo (abertura, máxima, mínima, fechamento, volume) em períodos e intervalos escolhidos | `Ticker.history()` em `yfinance/base.py` e `yfinance/scrapers/history.py`; exemplo no README do projeto; testes em `tests/test_prices.py` |
| RF2 | Baixar dados de vários ativos de uma vez | Função `download()` em `yfinance/multi.py`, linha 73; testes em `tests/test_download_concurrency.py` |
| RF3 | Consultar informações da empresa e demonstrações financeiras | `Ticker.info` e `Ticker.financials`, em `yfinance/scrapers/quote.py` e `yfinance/scrapers/fundamentals.py` |
| RF4 | Filtrar ações por critérios (setor, bolsa, indicadores) | `EquityQuery` em `yfinance/screener/query.py` e `screen()` em `yfinance/screener/screener.py`; testes em `tests/test_screener.py` |

## Requisitos não funcionais

| # | Requisito | Evidência |
| --- | --- | --- |
| RNF1 | **Resiliência:** a biblioteca deve se recuperar de bloqueios temporários do Yahoo sem quebrar o programa | Issues #2486 e #2495; antes não existia; implementado por nós em `YfData.get()` (`yfinance/data.py`) |
| RNF2 | **Segurança em threads:** o cache local deve funcionar com downloads paralelos | Commit `7d6d856` "Replace sqlite3 with peewee for 100% thread-safety" (03/09/2023), incluído na release 0.2.29; `yfinance/cache.py` |
| RNF3 | **Instalação leve:** dependências pesadas só são exigidas por quem usa a função | `yfinance/scrapers/history.py`, linhas 1392–1393: "Only import scipy if users actually want function. To avoid adding it to dependencies." |
| RNF4 | **Configurabilidade de rede:** o usuário pode definir novas tentativas para falhas de conexão | `YfConfig.network.retries` em `yfinance/config.py`, linha 32 (padrão 0) |

## Histórias de usuário e cenários

### H1. Histórico de preços

**Como** analista, **quero** baixar o histórico de preços de uma ação, **para** analisar como ela se comportou no período.

- **Cenário 1:** Dado que o ticker `PETR4.SA` existe, quando eu chamo `yf.Ticker("PETR4.SA").history(period="1mo")`, então recebo um DataFrame com as colunas Open, High, Low, Close e Volume.
- **Cenário 2:** Dado que o ticker não existe, quando eu peço o histórico com erros visíveis, então recebo um erro dizendo que os preços estão faltando, e não um erro de tipo. (Evidência: `test_invalid_ticker_raises_prices_missing_not_type_error`, linha 547 de `tests/test_prices.py`.)

### H2. Recuperação de bloqueio (nossa evolução)

**Como** desenvolvedor de um script que baixa muitos ativos, **quero** que a biblioteca tente de novo quando o Yahoo bloquear, **para** meu script não parar no meio.

- **Cenário 1:** Dado que o Yahoo responde 429 duas vezes e libera na terceira, quando eu faço a consulta, então recebo os dados depois de 3 tentativas. (`test_recupera_apos_429`)
- **Cenário 2:** Dado que o Yahoo responde 429 sempre, quando eu faço a consulta, então recebo `YFRateLimitError` depois de 3 tentativas, sem loop infinito. (`test_esgota_tentativas_e_lanca_erro`)

### H3. Crumb inválido (nossa evolução)

**Como** usuário, **quero** que uma resposta de erro do Yahoo não seja guardada como crumb, **para** que as próximas consultas não falhem por causa dela.

- **Cenário 1:** Dado que o Yahoo devolve o JSON "Invalid Cookie" da issue #2495 na busca do crumb, quando a biblioteca processa a resposta, então nada é salvo em `self._crumb`. (`test_json_error_is_not_saved`)
- **Cenário 2:** Dado que o Yahoo devolve um crumb válido, quando a biblioteca processa a resposta, então ele é salvo e reaproveitado sem nova requisição. (`test_valid_crumb_is_saved_and_reused`)

### H4. Screener

**Como** estudante de finanças, **quero** filtrar ações por critérios como bolsa e crescimento de lucro, **para** encontrar empresas sem olhar uma por uma.

- **Cenário 1:** Dado uma `EquityQuery` válida (ex.: ações da NASDAQ com crescimento de lucro abaixo de 15%), quando eu chamo `screen()`, então recebo a lista de ativos que atendem aos filtros. (Evidência: `test_fetch_query` em `tests/test_screener.py`.)
- **Cenário 2:** Dado uma consulta com um operador inválido, quando eu monto a `EquityQuery`, então recebo `ValueError('Invalid Operator Value')` antes de qualquer requisição. (Evidência: `yfinance/screener/query.py`, linha 35.)
