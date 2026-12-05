# 5. UML e compreensão do sistema

Diagramas feitos pelo Arthur em PlantUML e draw.io, conferidos no código do yfinance 1.8.0 e no nosso fork.

A primeira parte representa o sistema como ele é (os 5 diagramas pedidos no trabalho). A segunda mostra como a nossa evolução (PR #1) entra nele.

## Parte 1: o sistema (yfinance 1.8.0)

### Diagrama de contexto

![Diagrama de contexto](sistema_contexto.png)

### Diagrama de classes

![Diagrama de classes](sistema_classes.png)

### Diagrama de pacotes

![Diagrama de pacotes](sistema_pacotes.png)

### Diagrama de atividades: consulta ao histórico

![Diagrama de atividades](sistema_atividades.png)

### Diagrama de sequência: consulta ao histórico

![Diagrama de sequência](sistema_sequencia.png)

## Parte 2: a evolução (PR #1)

### Contexto com o tratamento de erros

![Contexto com o PR #1](pr1_contexto.png)

### Classes com as alterações do PR #1

![Classes com o PR #1](pr1_classes.jpg)

### Sequência do tratamento do HTTP 429

![Sequência do HTTP 429](pr1_sequencia_429.jpg)

## Correspondências com o código

| Elemento do diagrama | Arquivo / código |
| --- | --- |
| Classe `Ticker`, herda de `TickerBase` | `yfinance/ticker.py` (`class Ticker(TickerBase)`) |
| Classe `TickerBase` e atributo `_data: YfData` | `yfinance/base.py` |
| Decisão "PriceHistory já foi criado?" (atividades) | `_lazy_load_price_history()` em `yfinance/base.py` |
| Participante `PriceHistory` (sequência) | `yfinance/scrapers/history.py`, que chama `self._data.get` |
| Classe `YfData` e método `get()` | `yfinance/data.py`, metaclasse `SingletonMeta` |
| Função `_is_valid_crumb()` (classes do PR #1) | `yfinance/data.py` |
| Exceção `YFRateLimitError`, herda de `YFException` | `yfinance/exceptions.py` |
| Bloco "429 na requisição de dados" (sequência do PR #1) | `_make_request()` lança `YFRateLimitError`; `get()` captura, limpa `self._crumb` e tenta de novo |
| Pacote "Coletores de dados" | pasta `yfinance/scrapers/` |
