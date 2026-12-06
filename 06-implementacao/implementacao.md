# 7. Implementação experimental

- **Fork:** `https://github.com/gabriellopessouza695-ui/yfinance`
- **Branch:** `feature/retry-rate-limit`
- **Pull request:** https://github.com/gabriellopessouza695-ui/yfinance/pull/1
- **Revisão:** Arthur (colar o link da aprovação)
- **Versão original usada na comparação:** commit `2492a85`

## Como uma consulta funciona

```python
import yfinance as yf
dados = yf.Ticker("PETR4.SA").history(period="1mo")
```

1. O yfinance acessa o Yahoo e recebe um **cookie**.
2. Com o cookie, busca o **crumb** em `/v1/test/getcrumb`. É um código curto, tipo `AbC.dEf/gHi`.
3. Pede os dados levando cookie e crumb juntos.
4. Monta o DataFrame com os preços.

O crumb é guardado em `self._crumb` e reaproveitado nas próximas consultas. Toda requisição passa pelo `YfData.get()`, que chama o `_make_request()`.

## Mudança 1: retry no `YfData.get()`

**Antes:** uma única chamada ao `_make_request()`. Se viesse 429, o erro subia e o script quebrava.

**Depois:**

```python
def get(self, url, params=None, timeout=30, max_retries=3):
    for tentativa in range(max_retries):
        try:
            response = self._make_request(url,
                            request_method=self._session.get,
                            params=params,
                            timeout=timeout)
            limitado = response.status_code == 429   # 429 devolvido como resposta (raro)
        except YFRateLimitError:
            limitado = True                          # 429 na requisição de dados (lançado pelo _make_request)
            self._crumb = None                       # força buscar um crumb novo

        if not limitado:
            if self._is_this_consent_url(response.url):
                response = self._accept_consent_form(response, timeout)
            return response

        if tentativa < max_retries - 1:
            espera = (2 ** tentativa) + random.uniform(0, 1)
            utils.get_yf_logger().warning(...)
            _time.sleep(espera)

    raise YFRateLimitError()
```

| Parte | O que faz |
| --- | --- |
| `max_retries=3` | Parâmetro novo com valor padrão; quem chamava `get(url)` não precisa mudar |
| `for tentativa in range(max_retries)` | Até 3 tentativas |
| `except YFRateLimitError` | Captura o 429 da requisição de dados, que o `_make_request()` lança depois de trocar de estratégia e tentar de novo |
| `self._crumb = None` | Descarta o crumb para a próxima tentativa buscar um novo |
| `(2 ** tentativa) + random.uniform(0, 1)` | Backoff exponencial (cerca de 1 s, depois 2 s) mais jitter de 0 a 1 s |
| `utils.get_yf_logger().warning` | Avisa o usuário que está esperando, usando o logger do próprio projeto |
| `raise YFRateLimitError()` | Se todas falharem, lança o mesmo erro de antes, do mesmo jeito que o resto do arquivo |

**Por que no `get()`:** é a porta única de saída HTTP da biblioteca. Mudando ali, todas as funções ganham o retry sem mexer em mais nenhum arquivo.

**Por que não usamos uma biblioteca de retry** (como `tenacity`): seria uma dependência nova para todos os usuários por causa de umas 15 linhas. Usamos só `random` e `time`, que já vêm com o Python.

**Correção que fizemos no entendimento:** no começo achamos que o `except` capturava o 429 da busca do crumb. Lendo o `_make_request()`, vimos que ele já absorve esse erro e segue sem crumb. O que chega ao `get()` é o 429 da requisição de dados.

## Mudança 2: validar o crumb antes de salvar

**Antes**, em `_get_crumb_basic()` e `_get_crumb_csrf()`:

```python
self._crumb = crumb_response.text        # salva primeiro
if crumb_response.status_code == 429 or "Too Many Requests" in self._crumb:
    raise YFRateLimitError()             # lança, mas o texto continua salvo
if self._crumb is None or '<html>' in self._crumb:
    return None                          # retorna None, mas o valor continua salvo
```

**Depois:**

```python
crumb = crumb_response.text              # variável local
if crumb_response.status_code == 429 or (crumb is not None and "Too Many Requests" in crumb):
    raise YFRateLimitError()
if not _is_valid_crumb(crumb):
    return None                          # nada é salvo
self._crumb = crumb                      # só um crumb válido é salvo
```

A função nova `_is_valid_crumb()` recusa:

| Caso | Exemplo | Ligado a |
| --- | --- | --- |
| Vazio | `''`, `'   '` | a estratégia basic aceitava vazio |
| Texto de rate limit | `Too Many Requests` | #2486 |
| HTML | `<html lang="en">`, `<!DOCTYPE html>` | o código antigo só detectava `<html>` exato |
| JSON de erro | `{"finance":{"error":{"code":"Unauthorized",...}}}` | #2495 |

Um crumb de verdade, como `AbC.dEf/gHi`, continua passando.

As duas mudanças se complementam: o `self._crumb = None` no `get()` **limpa depois** do erro; a validação **impede que o erro seja salvo**.

## Testes

Todos são testes unitários com `unittest.mock`, **sem nenhuma requisição real ao Yahoo**. Não dá para pedir ao Yahoo que bloqueie quando a gente quer, e forçar isso de propósito seria sobrecarregar o servidor deles. A issue aberta [#2261](https://github.com/ranaroussi/yfinance/issues/2261) mostra que os próprios mantenedores chegaram à mesma conclusão: testes que buscam dados reais falham por instabilidade, e a saída é usar dados falsos.

### `tests/test_retry.py` (5 testes)

| Teste | Simula | Confere |
| --- | --- | --- |
| `test_sucesso_na_primeira_tentativa` | 200 direto | 1 requisição e nenhuma espera |
| `test_recupera_apos_429` | 429, 429, 200 | Devolve 200 depois de 3 requisições e 2 esperas |
| `test_esgota_tentativas_e_lanca_erro` | 429 sempre | Lança `YFRateLimitError` depois de 3 tentativas |
| `test_recupera_apos_429_no_crumb` | Exceção, depois 200 | Se recupera |
| `test_espera_cresce_exponencialmente` | 429 sempre, 4 tentativas | Cada espera é maior que a anterior |

### `tests/test_cookie_crumb_degradation.py`, classe `TestCrumbValidation` (6 testes)

| Teste | Simula | Confere |
| --- | --- | --- |
| `test_valid_crumb_is_saved_and_reused` | `AbC.dEf/gHi` | Salva e reaproveita sem nova requisição |
| `test_json_error_is_not_saved` | JSON da #2495 | Retorna `None` e não salva |
| `test_too_many_requests_is_not_saved` | 429 com "Too Many Requests" | Lança o erro e não salva |
| `test_html_is_not_saved` | 3 tipos de HTML | Não salva |
| `test_empty_crumb_is_not_saved` | `''` e espaços | Não salva |
| `test_is_valid_crumb_helper` | 1 válido e 8 inválidos | Só aceita o válido |

Cada um roda nas duas estratégias (basic e csrf). O `setUp` limpa `YfData._instances`, porque o `YfData` é um singleton que guarda crumb e cookie entre testes, e fixa `YfConfig.network.retries = 0`.

### Dois retries diferentes no projeto

| | `YfConfig.network.retries` (já existia) | Retry do 429 (nosso) |
| --- | --- | --- |
| Onde | Dentro do `_make_request()` | No `get()` |
| Trata | Falha sem resposta: timeout, conexão caída | Resposta recusada: 429 |
| Padrão | 0 (desligado) | 3 tentativas |
| Jitter | Não | Sim |

Um 429 é uma resposta HTTP, não uma exceção de rede, por isso o retry antigo nunca o tratava.

## Resultados

| Execução | Resultado |
| --- | --- |
| `test_retry.py` + `test_cookie_crumb_degradation.py` (nossa versão) | 17 passaram, 0 falhas |
| Mesmos testes na versão original (`2492a85`) | 23 falhas |
| Suíte completa (nossa versão) | 316 passaram, 24 falharam |

**As 24 falhas não vieram da mudança.** Foram rodadas também na versão original e falharam igual:

- 11 por falta do `scipy` / `sklearn`, dependências opcionais
- 11 de testes que acessam o Yahoo de verdade (timeout, dados vazios)
- 2 instáveis, que passaram na segunda rodada

## Comparação lado a lado

| Cenário | Original | Nossa versão |
| --- | --- | --- |
| Yahoo responde 429, 429, 200 | Para no erro | Chega nos dados |
| JSON de erro da #2495 na busca do crumb | Fica salvo como crumb | Não é salvo |
| Crumb válido | Salvo | Salvo (sem mudança) |
| 200 de primeira | Funciona | Funciona igual |
| 429 constante | 2 requisições | 6 requisições (limitação conhecida) |

Relatório completo e comandos para reproduzir: [`comparacao/RESULTADOS.md`](comparacao/RESULTADOS.md). Os scripts e as saídas brutas estão na mesma pasta.

## Como reproduzir

```bash
# testes da mudança
python -m pytest tests/test_retry.py tests/test_cookie_crumb_degradation.py -v

# diff completo contra a versão original
git diff 2492a85 -- yfinance/data.py

# comparação original x nossa: copie 06-implementacao/comparacao/ para ao lado
# do fork clonado e rode da pasta que contém os dois (ver comparacao/RESULTADOS.md, seção 6)
python comparacao/rodar_tudo.py --sem-ticker
```

## Revisão de código

O Arthur revisou o PR #1 e apontou que `test_espera_cresce_exponencialmente` só verificava se as esperas cresciam, então um backoff linear também passaria. Conferimos trocando o backoff por linear (1, 2, 3 s): o teste antigo continuava passando. Corrigimos fixando o jitter em 0 com mock e conferindo os valores exatos `[1, 2, 4]` (commit `c466e6d`). Depois disso ele aprovou o PR, e fizemos o merge na `main` do fork (commit `995d419`).

## Evidências (pasta `evidencias/`)

| Arquivo | O que mostra |
| --- | --- |
| [`pytest_17_passed.png`](evidencias/pytest_17_passed.png) | Os 17 testes da mudança passando, já com o teste ajustado na revisão |
| [`data_py_contra_original.png`](evidencias/data_py_contra_original.png) | `git diff` do `data.py` contra a versão original e as linhas de `_is_valid_crumb` e `max_retries` |
| [`revisao_arthur.png`](evidencias/revisao_arthur.png) | Comentário de revisão do Arthur no PR #1 |
| [`commit_correcao_c466e6d.png`](evidencias/commit_correcao_c466e6d.png) | Commit e push da correção pedida na revisão |
| [`aprovacao_arthur.png`](evidencias/aprovacao_arthur.png) | Aprovação do Arthur antes do merge |

As saídas completas dos testes e da comparação com a versão original estão em texto na pasta [`comparacao/`](comparacao/).
