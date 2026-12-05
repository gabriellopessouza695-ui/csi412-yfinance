# 5. UML e compreensão do sistema

> Responsável: Arthur. Os diagramas de sequência e de atividades abaixo são rascunhos baseados no código que analisamos; conferir no código antes de entregar. Faltam contexto, classes e pacotes.

## Diagrama de sequência (rascunho): uma consulta de histórico

```mermaid
sequenceDiagram
    participant U as Usuário
    participant T as Ticker (ticker.py / base.py)
    participant H as scrapers/history.py
    participant D as YfData (data.py)
    participant Y as Yahoo Finance

    U->>T: Ticker("PETR4.SA").history(period="1mo")
    T->>H: busca o histórico
    H->>D: get(url, params)
    D->>D: _make_request()
    D->>Y: GET /v1/test/getcrumb (com cookie)
    Y-->>D: crumb
    D->>D: _is_valid_crumb(crumb) e salva em self._crumb
    D->>Y: GET dados (cookie + crumb)
    Y-->>D: JSON com preços
    D-->>H: resposta
    H-->>T: DataFrame
    T-->>U: DataFrame
```

## Diagrama de atividades (rascunho): retry no `get()`

```mermaid
flowchart TD
    A([get chamado]) --> B[_make_request]
    B --> C{Recebeu 429?}
    C -- Não --> D{Página de consentimento?}
    D -- Sim --> E[Aceita o formulário]
    D -- Não --> F([Devolve a resposta])
    E --> F
    C -- Sim --> G[Descarta o crumb]
    G --> H{Ainda há tentativas?}
    H -- Sim --> I[Espera 2^tentativa + aleatório]
    I --> B
    H -- Não --> J([Lança YFRateLimitError])
```

## Diagramas que faltam

- **Contexto:** usuário/script, yfinance, Yahoo Finance, PyPI (instalação)
- **Classes:** `Ticker` herda de `TickerBase`; `TickerBase` usa `YfData` e os scrapers; `YfData` usa `SingletonMeta`; `YFRateLimitError` herda de `YFException`
- **Pacotes:** `yfinance/`, `yfinance/scrapers/`, `yfinance/domain/`, `yfinance/screener/`, `tests/`

## Correspondências com o código (mínimo de 5)

| Elemento do diagrama | Arquivo / código |
| --- | --- |
| Classe `Ticker` | `yfinance/ticker.py` |
| Classe `TickerBase` | `yfinance/base.py` |
| Classe `YfData` e método `get()` | `yfinance/data.py` |
| Atividade "verifica o crumb" | `_is_valid_crumb()` em `yfinance/data.py` |
| Exceção `YFRateLimitError` | `yfinance/exceptions.py` |
| Pacote `scrapers` | pasta `yfinance/scrapers/` |
