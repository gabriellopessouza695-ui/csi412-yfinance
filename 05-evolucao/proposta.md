# 6. Evolução proposta

## 6.1 Proposta

**Problema.** Quando o Yahoo bloqueia as requisições com erro 429 (Too Many Requests), o yfinance lança `YFRateLimitError` e o script de quem está usando quebra. Além disso, olhando o código, vimos que o yfinance guardava a resposta do Yahoo como crumb **antes** de conferir se ela era válida. Se viesse uma mensagem de erro, ela ficava salva e era reenviada em todas as consultas seguintes.

**Quem sofre com isso.** Principalmente quem baixa dados de muitos ativos de uma vez: analistas, estudantes e scripts que rodam sozinhos todo dia. Na issue #2614, por exemplo, um usuário tentou baixar 100 tickers e 80 falharam por esse erro.

**Evidências:**

| Evidência | Status | O que mostra |
| --- | --- | --- |
| [#2486](https://github.com/ranaroussi/yfinance/issues/2486) | Aberta | Usuário recebe "Too Many Requests". O log do mantenedor mostra a falha na busca do crumb. Tentaram contornar com cache e limitador de taxa por fora da biblioteca, mas o mantenedor disse que isso não funciona com a sessão `curl_cffi`. Um usuário pediu que a solução ficasse dentro da biblioteca. |
| [#2495](https://github.com/ranaroussi/yfinance/issues/2495) | Aberta | O JSON de erro `{"finance":{"result":null,"error":{"code":"Unauthorized","description":"Invalid Cookie"}}}` foi salvo como se fosse o crumb. |
| Código da versão 1.8.0 | — | `YfData.get()` não tinha nenhuma nova tentativa para o 429. `_get_crumb_basic()` e `_get_crumb_csrf()` faziam `self._crumb = resposta.text` antes de validar. |
| [#2422](https://github.com/ranaroussi/yfinance/issues/2422), [#2480](https://github.com/ranaroussi/yfinance/issues/2480), [#2614](https://github.com/ranaroussi/yfinance/issues/2614) | Fechadas | O rate limit é recorrente. Foram fechadas porque os mantenedores corrigiram a causa do bloqueio (troca para `curl_cffi`), mas a biblioteca continuou sem se recuperar sozinha. |
| [Discussion #2431](https://github.com/ranaroussi/yfinance/discussions/2431) | — | Ainda havia relatos do erro em janeiro de 2026. |

Importante: o pedido principal da #2486 é sobre **cache**, não sobre retry. Usamos ela porque relata o rate limit e mostra que não há como se proteger por fora da biblioteca.

**O que propomos.**

1. Colocar retry dentro do `YfData.get()`: se vier 429, espera um pouco e tenta de novo, até 3 vezes. A espera dobra a cada tentativa (backoff exponencial) e tem um valor aleatório pequeno somado (jitter), para não ficar todo mundo tentando no mesmo segundo.
2. Validar o crumb antes de salvar, com uma função `_is_valid_crumb()` usada pelas duas estratégias de busca.

**Benefício.** O programa aguenta bloqueios rápidos sem quebrar, e um crumb inválido não contamina mais as consultas seguintes.

**Prioridade: média.** A biblioteca funciona na maior parte do tempo, mas quando o 429 acontece ele derruba o script inteiro, e isso é frequente para quem baixa muitos ativos.

## 6.2 MVP

**O que foi desenvolvido:**

- Retry no `YfData.get()`, com o parâmetro opcional `max_retries=3`
- Função `_is_valid_crumb()` e a reordenação de `_get_crumb_basic()` e `_get_crumb_csrf()` para validar antes de salvar
- 5 testes em `tests/test_retry.py` e 6 testes na classe `TestCrumbValidation` de `tests/test_cookie_crumb_degradation.py`

**Valor entregue.** Recuperação automática do 429 e proteção contra crumb inválido, sem mudar o jeito de usar a biblioteca.

**O que ficou de fora, de propósito:**

| Ideia | Por que ficou de fora |
| --- | --- |
| Não trocar de estratégia de cookie quando vier 429 | Faz sentido técnico, mas muda o comportamento da biblioteca e exige mais justificativa |
| Apagar o cookie inválido do `cookies.db` | Mexe no banco local; mais difícil de testar com mock |
| Retry também no `post()` | Extensão natural, mas não aparece nas issues |
| Cooldown compartilhado entre threads no `download()` | Exige mais desenho; ligado à #2614 |
| Retry para erros 500 e 503 | Fora do problema relatado |
| Unificar com `YfConfig.network.retries` | Deixaria o número de tentativas configurável num lugar só |

**Justificativa.** Focamos nos dois defeitos que aparecem em issues abertas, mexendo no menor pedaço de código possível para não correr risco de quebrar outras partes, e cabendo no prazo da disciplina.

## 6.3 Análise de impacto

As mudanças ficaram concentradas em `yfinance/data.py`. Como toda requisição da biblioteca passa pelo `YfData.get()`, na prática tudo ganha o retry: `Ticker.history()`, `Ticker.info`, `download()` etc.

| Item | Impacto |
| --- | --- |
| Classes | `YfData` alterada |
| Módulos | `yfinance/data.py` |
| Funções | `get()` alterada; `_get_crumb_basic()` e `_get_crumb_csrf()` reordenadas; `_is_valid_crumb()` criada |
| APIs | `get()` ganhou o parâmetro opcional `max_retries`. Quem já usava não precisa mudar nada |
| Interfaces públicas | Nenhuma mudança: `Ticker`, `Tickers` e `download()` funcionam igual |
| Banco de dados | Nenhuma mudança no cache de cookies |
| Testes | Arquivo novo `tests/test_retry.py`; classe nova em `tests/test_cookie_crumb_degradation.py`, arquivo que já existia no projeto |
| Documentação | Ainda não; valeria mencionar o retry na documentação oficial |

**Efeitos colaterais e limitação que descobrimos:**

- Quando o Yahoo bloquear, a chamada pode demorar alguns segundos a mais antes de dar certo ou de falhar de vez.
- Com 429 constante, a nossa versão faz **6 requisições** de dados antes de desistir, contra **2** da original. Isso acontece porque o `_make_request()`, que não alteramos, já troca de estratégia e tenta mais uma vez por dentro. Cada tentativa do `get()` acaba gastando 2 requisições.
- A única diferença de comportamento na busca do crumb é que a estratégia basic agora também rejeita crumb vazio, como a csrf já fazia.
