# 9. Uso de inteligência artificial

## Ferramentas e objetivo

| Ferramenta | Uso |
| --- | --- |
| Claude (chat) | Compreensão de código e de conceitos (crumb, backoff, mock), pesquisa de issues, revisão textual, revisão dos diagramas UML contra o código, organização do `uml.md`, montagem dos slides e redesenho dos diagramas em PlantUML para os slides, a partir dos diagramas do Arthur |
| Claude Code | Análise do código, geração de alternativas de melhoria, implementação da validação do crumb e comparação entre a versão original e a nossa |

## Principais prompts

1. Pedir sugestões de softwares livres de mercado financeiro que cumprissem as regras do trabalho.
2. Pedir a explicação, linha por linha, do método `YfData.get()` e do fluxo do crumb.
3. Pedir ao Claude Code uma análise de pontos frágeis ligados às issues #2486 e #2495, citando arquivo e linha, sem alterar arquivos.
4. Pedir ao Claude Code a implementação apenas da validação do crumb e a comparação com o commit original `2492a85`.

## Resultados utilizados

- A escolha do yfinance e a ideia do retry com backoff e jitter, que implementamos no `get()`
- A validação do crumb (`_is_valid_crumb()`), escolhida por nós entre 5 alternativas sugeridas
- Os scripts de comparação da pasta `06-implementacao/comparacao/`

## Resultados descartados ou corrigidos

| O que a IA sugeriu | O que verificamos |
| --- | --- |
| Usar `logger.warning(...)` | Não existe `logger` em `data.py`; o projeto usa `utils.get_yf_logger()` |
| `raise YFRateLimitError("mensagem")` | O projeto sempre lança sem mensagem |
| As issues #2422 e #2480 estariam abertas | Estavam fechadas |
| O `except` do `get()` capturaria o 429 da busca do crumb | O `_make_request()` já absorve esse erro; ao `get()` chega o 429 da requisição de dados |
| O PR #1675 seria a troca do sqlite3 pelo peewee | É um hotfix de banco; a troca é o commit `7d6d856` |

## Como verificamos

- Conferimos cada trecho no código (`git diff 2492a85 -- yfinance/data.py`)
- Rodamos os testes nós mesmos e alteramos regras da validação de propósito para ver os testes falharem
- Rodamos os mesmos cenários na versão original e na nossa
- Abrimos cada issue e commit no GitHub para conferir status e data
