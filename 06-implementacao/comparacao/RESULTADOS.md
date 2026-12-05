# Comparação: yfinance original × nossa versão (retry 429 + validação do crumb)

Nossa versão corrige os dois problemas nos cenários simulados. Com 429 seguido de 200, ela se recupera e devolve 200, onde a original lançava erro. Ela também nunca guarda um crumb inválido (JSON de erro da #2495, "Too Many Requests", HTML ou vazio), enquanto a original guardava e reenviava esse valor nas chamadas seguintes.

Em todos os cenários do caminho normal (D e I), as duas versões se comportam igual. Toda a comparação roda sem rede, só com `unittest.mock`. A única exceção é o `tests/test_ticker.py` da regressão, que acessa o Yahoo e **não chegou a terminar** (ver seção 5).

## 1. Versões comparadas

| Versão | Pasta | Código |
| --- | --- | --- |
| Original | `yfinance-original\`: git worktree criado ao lado do fork clonado (seção 6) | commit `2492a853aee975b4f39f230ad763298f039e37ae` — "Merge pull request #3037", 1.8.0 |
| Nossa | `yfinance\`: pasta do fork clonado | branch `feature/retry-rate-limit`: commits `cbcdd1a` e `81f1cfe` (retry), `998becd` (validação do crumb) e `100eb40` (ajuste de comentários) |

**Como o commit original foi escolhido:** `git merge-base HEAD main` devolve `2492a85`, o ponto onde a branch saiu da `main`.

**Como confirmamos que ele não tem as nossas mudanças:**
- `git merge-base --is-ancestor cbcdd1a 2492a85` sai com código 1, ou seja, o commit do retry não faz parte do original.
- No `data.py` do original, `get()` não tem `max_retries` nem laço de retry. `_is_valid_crumb` não existe, e `tests/test_retry.py` também não.

Cada execução imprime de onde o `yfinance` foi importado, como na linha `yfinance importado de: ...`, para provar que a versão certa foi testada. Isso é necessário porque o pacote também está instalado em modo editável.

## 2. Como os cenários são simulados

O `cenarios.py` recebe a pasta da versão e importa o yfinance de lá. Antes de cada cenário, ele:
- cria uma instância nova de `YfData`, removendo o singleton de `SingletonMeta._instances`;
- desliga o cookie: `_load_cookie_curlCffi`/`_save_cookie_curlCffi` retornam `False` e `_get_cookie_basic`/`_get_cookie_csrf` retornam `True`;
- troca `time.sleep` por um mock, para contar as esperas sem esperar de verdade;
- fixa `YfConfig.network.retries = 0`.

O retry foi medido em dois níveis:
- **Nível 1, HTTP simulado:** só `session.get` é falso. Roda a pilha real: `get()` → `_make_request()` → busca do crumb → troca de estratégia.
- **Nível 2, `_make_request` mockado:** mesma técnica de `tests/test_retry.py`.

O `get()` é sempre chamado **sem** `max_retries`, porque a versão original não aceita esse parâmetro.

## 3. Resultados por cenário

### 3.1 Retry, nível 1: HTTP simulado

| Cenário | Original | Nossa | O que mudou |
| --- | --- | --- | --- |
| A. 429, 429, depois 200 | `YFRateLimitError`; 2 req. de dados; 0 sleeps | **status 200**; 3 req.; 1 sleep | Nossa se recupera. São 2 tentativas, não 3: o `_make_request` já repete uma vez por dentro (troca de estratégia) antes de lançar o erro |
| B. Sempre 429 | `YFRateLimitError`; 2 req.; 0 sleeps | `YFRateLimitError`; **6 req.**; 2 sleeps | O resultado final é igual (erro). Nossa insiste 3 vezes com espera e faz 3× mais requisições (6 de dados + 6 getcrumb) antes de desistir |
| C. getcrumb responde 429, depois dados 200 | status 200; 1 req.; 0 sleeps; `self._crumb = 'Too Many Requests'`; a chamada seguinte envia `crumb=Too Many Requests` | status 200; 1 req.; 0 sleeps; `self._crumb = None`; a chamada seguinte envia `crumb=AbC.dEf/gHi` | **O retry não muda nada aqui**: o 429 do crumb é absorvido dentro de `_make_request` e nunca chega ao `get()`. A diferença vem da validação do crumb: a original deixa "Too Many Requests" salvo e o reenvia (#2486) |
| D. 200 de primeira | status 200; 1 req.; 0 sleeps | status 200; 1 req.; 0 sleeps | **Nenhuma diferença** (caminho normal preservado) |

### 3.2 Retry, nível 2: `_make_request` mockado

| Cenário | Original | Nossa | O que mudou |
| --- | --- | --- | --- |
| A. devolve 429, 429, 200 | devolve a resposta 429; 1 chamada; 0 sleeps | **status 200**; 3 chamadas; 2 sleeps | Nossa repete com espera crescente |
| B. sempre 429 | devolve a resposta 429; 1 chamada | `YFRateLimitError`; 3 chamadas; 2 sleeps | Nossa tenta 3× e sinaliza o rate limit com exceção |
| C. lança `YFRateLimitError`, depois 200 | `YFRateLimitError`; 1 chamada | **status 200**; 2 chamadas; 1 sleep | Nossa se recupera |
| D. devolve 200 | status 200; 1 chamada | status 200; 1 chamada | **Nenhuma diferença** |

Observação: na pilha real, `_make_request` **nunca devolve** uma resposta 429; ele lança `YFRateLimitError` (`data.py`, `if response.status_code == 429: raise`). Por isso os casos A e B deste nível só acontecem com mock, e o nível 1 é o mais fiel ao uso real.

### 3.3 Crumb: chamada direta a `_get_crumb_basic` e `_get_crumb_csrf`

A 1ª chamada recebe a resposta do cenário. A 2ª chamada recebe um crumb válido, para mostrar se o valor salvo na 1ª é reaproveitado. As duas estratégias se comportam igual, exceto em H (indicado na tabela).

| Cenário | Original: retorno / `self._crumb` / 2ª chamada | Nossa: retorno / `self._crumb` / 2ª chamada | O que mudou |
| --- | --- | --- | --- |
| E. JSON da #2495 (HTTP 401) | o JSON / o JSON / **o JSON de novo** | `None` / `None` / `AbC.dEf/gHi` | Original usa o JSON de erro como crumb (#2495) |
| F. "Too Many Requests" (HTTP 429) | `YFRateLimitError` / `'Too Many Requests'` / **`'Too Many Requests'`** | `YFRateLimitError` / `None` / `AbC.dEf/gHi` | Ambas lançam a exceção; só a original deixa o texto salvo e o reaproveita |
| G1. `<html lang="en">` (HTTP 200) | o HTML / o HTML / **o HTML** | `None` / `None` / `AbC.dEf/gHi` | Original só detectava o texto exato `<html>` |
| G2. `<!DOCTYPE html><html>…` (HTTP 200) | `None` / o HTML / **o HTML** | `None` / `None` / `AbC.dEf/gHi` | O retorno é igual (`None`). Mas a original deixa o HTML salvo e o devolve na 2ª chamada |
| H. texto vazio, basic | `''` / `''` / `''` | `None` / `None` / `AbC.dEf/gHi` | Original aceitava vazio na basic |
| H. texto vazio, csrf | `None` / `''` / `''` | `None` / `None` / `AbC.dEf/gHi` | O retorno é igual; a original deixa `''` salvo e o reaproveita |
| I. crumb válido `AbC.dEf/gHi` | válido / válido / válido (1 requisição) | válido / válido / válido (1 requisição) | **Nenhuma diferença** (crumb válido continua sendo salvo e reutilizado) |

A tabela completa gerada automaticamente, com todas as colunas, está em [`tabela_cenarios.md`](tabela_cenarios.md).

## 4. Testes vermelho/verde

Foram rodados `test_retry.py` (5 testes) e a classe `TestCrumbValidation` (6 testes, 28 subtestes) contra as duas versões, a partir de cópias em [`testes_copiados/`](testes_copiados/) (pasta `06-implementacao/comparacao/testes_copiados/` deste repositório, gerada pelo `rodar_tudo.py`).

| Versão | Resultado | Arquivo |
| --- | --- | --- |
| Original | **23 falhas**, 6 testes passaram, 2 subtestes passaram | [`vermelho_verde_original.txt`](vermelho_verde_original.txt) |
| Nossa | 11 testes passaram, 28 subtestes passaram, **0 falhas** | [`vermelho_verde_nossa.txt`](vermelho_verde_nossa.txt) |

**Como ler as 23 falhas:** são 4 testes de retry, mais 1 teste (`test_is_valid_crumb_helper`), mais 18 subtestes. O pytest marca o teste pai como `PASSED` mesmo quando seus subtestes falham. Por isso a linha "6 passed" da original inclui testes cujos subtestes falharam (aparecem como `SUBFAILED`).

**Por que cada teste falha na original:**

| Teste | Na original | Motivo |
| --- | --- | --- |
| `test_recupera_apos_429`, `test_esgota_tentativas_e_lanca_erro`, `test_recupera_apos_429_no_crumb`, `test_espera_cresce_exponencialmente` | falham | `TypeError: YfData.get() got an unexpected keyword argument 'max_retries'`. A falha é **de assinatura**: o teste passa `max_retries`, que só existe na nossa versão. O comportamento em si foi medido sem esse parâmetro no nível 2 dos cenários (seção 3.2) |
| `test_sucesso_na_primeira_tentativa` | **passa** | Caminho normal (200 de primeira), igual nas duas versões. Não é um teste vermelho |
| `test_json_error_is_not_saved` | 4 subtestes falham | `AssertionError: '{"finance":...Invalid Cookie"}}}' is not None`: o JSON é devolvido como crumb |
| `test_too_many_requests_is_not_saved` | 4 subtestes falham | `AssertionError: 'Too Many Requests' is not None`: a exceção é lançada, mas o texto fica em `self._crumb` |
| `test_html_is_not_saved` | 6 subtestes falham | O HTML é devolvido como crumb (`<html lang="en">`) ou fica salvo em `self._crumb` (`<html>`, `<!DOCTYPE html>`) |
| `test_empty_crumb_is_not_saved` | 4 subtestes falham | basic devolve `''`/`'   '`; csrf retorna `None` mas deixa o valor em `self._crumb` |
| `test_is_valid_crumb_helper` | falha | `TypeError: 'NoneType' object is not callable`: a função `_is_valid_crumb` não existe na original |
| `test_valid_crumb_is_saved_and_reused` | **passa** | Crumb válido: comportamento igual nas duas versões, como esperado. Não é um teste vermelho |

**Única adaptação na cópia:** em `testes_copiados/test_cookie_crumb_degradation.py`, o import de `_is_valid_crumb` virou opcional (`try/except ImportError`, marcado com `[comparacao]`). Sem isso, o arquivo nem seria coletado na versão original. O `test_retry.py` foi copiado sem mudança. Os arquivos originais dos testes não foram alterados.

## 5. Regressão

| Arquivo | Original | Nossa | Conclusão |
| --- | --- | --- | --- |
| `test_retry.py` (cópia) | 4 falham, 1 passa (seção 4) | 5 passam | Falhas esperadas na original |
| `test_cookie_crumb_degradation.py` (cópia): 6 testes antigos de `TestCookieFetchDegradation` | **6 passam** | **6 passam** | **Sem regressão**: o comportamento antigo de cookie, crumb e proxy está preservado |
| `test_cookie_crumb_degradation.py` (cópia): `TestCrumbValidation` | mesmas falhas da seção 4 | todos passam | Falhas esperadas na original |
| `tests/test_ticker.py` | **não concluído** | **não concluído** | A execução completa foi interrompida durante o `test_ticker.py` da versão original. Esse teste acessa o Yahoo de verdade e leva vários minutos |

Totais das saídas salvas ([`regressao_original.txt`](regressao_original.txt) e [`regressao_nossa.txt`](regressao_nossa.txt), sem `test_ticker.py`): original com 23 falhas, 12 testes aprovados e 2 subtestes aprovados; nossa com 17 testes aprovados, 28 subtestes aprovados e 0 falhas.

**Limitação:** a regressão do `test_ticker.py` não foi concluída porque esse arquivo acessa o Yahoo de verdade. Os demais testes desta comparação não dependem de rede.

## 6. Como reproduzir

Os scripts esperam três pastas lado a lado. O `rodar_tudo.py` procura `..\yfinance` e `..\yfinance-original` a partir da pasta onde ele está:

```
<pasta de trabalho>\
├── yfinance\            fork clonado, branch feature/retry-rate-limit
├── yfinance-original\   worktree do commit 2492a85 (passo 1 abaixo)
└── comparacao\          cópia da pasta 06-implementacao/comparacao/ deste repositório
```

Todos os comandos são para PowerShell e rodam a partir da `<pasta de trabalho>`. Nenhum deles altera os repositórios: as saídas vão para `comparacao\`. Os arquivos `.json` são gerados pelo `rodar_tudo.py` e não estão neste repositório. A pasta `testes_copiados\` está em `06-implementacao/comparacao/testes_copiados/`; o `rodar_tudo.py` a recria a cada execução.

1. Criar a versão original (só uma vez):

```powershell
git -C yfinance merge-base HEAD main
```
```powershell
git -C yfinance worktree add --detach ..\yfinance-original 2492a85
```

2. Rodar tudo, exceto `test_ticker.py` (cerca de 10 s, sem rede):

```powershell
python comparacao\rodar_tudo.py --sem-ticker
```

3. Rodar tudo, incluindo `test_ticker.py` (vários minutos, usa a rede):

```powershell
python comparacao\rodar_tudo.py
```

Comandos individuais, equivalentes ao que o `rodar_tudo.py` executa (os dois últimos precisam de `testes_copiados\`, criada pelo passo 2):

```powershell
python comparacao\cenarios.py yfinance-original comparacao\cenarios_original.json
```
```powershell
python comparacao\cenarios.py yfinance comparacao\cenarios_nossa.json
```
```powershell
python comparacao\comparar.py comparacao\cenarios_original.json comparacao\cenarios_nossa.json
```
```powershell
cd yfinance-original; python -m pytest -p no:cacheprovider -v --tb=short ..\comparacao\testes_copiados\test_retry.py ..\comparacao\testes_copiados\test_cookie_crumb_degradation.py::TestCrumbValidation; cd ..
```
```powershell
cd yfinance; python -m pytest -p no:cacheprovider -v --tb=short ..\comparacao\testes_copiados\test_retry.py ..\comparacao\testes_copiados\test_cookie_crumb_degradation.py::TestCrumbValidation; cd ..
```

O pytest precisa rodar **dentro da pasta da versão** (`cd`), porque é assim que `import yfinance` carrega aquela versão.

As saídas `.txt` desta pasta foram geradas numa máquina com essa mesma estrutura. Por isso, os caminhos absolutos que aparecem nelas são os daquela máquina.

Para remover a versão original depois:

```powershell
git -C yfinance worktree remove ..\yfinance-original
```

## 7. Arquivos desta pasta

| Arquivo | Conteúdo |
| --- | --- |
| [`RESULTADOS.md`](RESULTADOS.md) | Este relatório |
| [`cenarios.py`](cenarios.py) | Cenários A–I contra uma versão (sem rede) |
| [`comparar.py`](comparar.py) | Gera as tabelas lado a lado a partir dos JSON |
| [`rodar_tudo.py`](rodar_tudo.py) | Roda os passos 3–5 e salva as saídas brutas |
| [`cenarios_original.txt`](cenarios_original.txt) / [`cenarios_nossa.txt`](cenarios_nossa.txt) | Saída bruta dos cenários (os `.json` são regerados pelo `rodar_tudo.py`) |
| [`tabela_cenarios.md`](tabela_cenarios.md) | Tabela completa lado a lado |
| [`vermelho_verde_original.txt`](vermelho_verde_original.txt) / [`vermelho_verde_nossa.txt`](vermelho_verde_nossa.txt) | Saída bruta do pytest (passo 4) |
| [`regressao_original.txt`](regressao_original.txt) / [`regressao_nossa.txt`](regressao_nossa.txt) | Saída bruta do pytest (passo 5, sem `test_ticker.py`) |

A pasta [`testes_copiados/`](testes_copiados/) (`06-implementacao/comparacao/testes_copiados/`) tem as cópias dos testes do fork usadas nas duas versões e um `conftest.py` que imprime de onde o yfinance foi importado. O `rodar_tudo.py` a recria a cada execução.
