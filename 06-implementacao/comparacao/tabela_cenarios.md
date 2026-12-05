# cwd: C:\Users\gabri\comparacao
# comando: C:\Users\gabri\AppData\Local\Programs\Python\Python312\python.exe C:\Users\gabri\comparacao\comparar.py C:\Users\gabri\comparacao\cenarios_original.json C:\Users\gabri\comparacao\cenarios_nossa.json

### Retry, nível 1: HTTP simulado

| Cenário | Resultado (original) | Resultado (nossa) | Req. dados (original) | Req. dados (nossa) | Sleeps (original) | Sleeps (nossa) | self._crumb final (original) | self._crumb final (nossa) | Crumb na chamada seguinte (original) | Crumb na chamada seguinte (nossa) | Mudou? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. Yahoo responde 429, 429 e depois 200 | `YFRateLimitError` | `status 200` | `2` | `3` | `0` | `1` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | sim |
| B. Yahoo responde sempre 429 | `YFRateLimitError` | `YFRateLimitError` | `2` | `6` | `0` | `2` | `AbC.dEf/gHi` | `None` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | sim |
| C. getcrumb responde 429 (YFRateLimitError) e depois dados 200 | `status 200` | `status 200` | `1` | `1` | `0` | `0` | `Too Many Requests` | `None` | `Too Many Requests` | `AbC.dEf/gHi` | sim |
| D. Yahoo responde 200 de primeira | `status 200` | `status 200` | `1` | `1` | `0` | `0` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | `AbC.dEf/gHi` | **não** |

### Retry, nível 2: _make_request mockado

| Cenário | Resultado (original) | Resultado (nossa) | Chamadas (original) | Chamadas (nossa) | Sleeps (original) | Sleeps (nossa) | Mudou? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A. _make_request devolve 429, 429, 200 | `status 429` | `status 200` | `1` | `3` | `0` | `2` | sim |
| B. _make_request devolve sempre 429 | `status 429` | `YFRateLimitError` | `1` | `3` | `0` | `2` | sim |
| C. _make_request lança YFRateLimitError, depois 200 | `YFRateLimitError` | `status 200` | `1` | `2` | `0` | `1` | sim |
| D. _make_request devolve 200 | `status 200` | `status 200` | `1` | `1` | `0` | `0` | **não** |

### Crumb

| Cenário | Retorno (original) | Retorno (nossa) | self._crumb (original) | self._crumb (nossa) | 2ª chamada (original) | 2ª chamada (nossa) | Mudou? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E-basic. JSON de erro da #2495 (HTTP 401) [basic] | `'{"finance":{"result":null,"error":{"code"...` | `None` | `'{"finance":{"result":null,"error":{"code"...` | `None` | `'{"finance":{"result":null,"error":{"code"...` | `'AbC.dEf/gHi'` | sim |
| E-csrf. JSON de erro da #2495 (HTTP 401) [csrf] | `'{"finance":{"result":null,"error":{"code"...` | `None` | `'{"finance":{"result":null,"error":{"code"...` | `None` | `'{"finance":{"result":null,"error":{"code"...` | `'AbC.dEf/gHi'` | sim |
| F-basic. Texto 'Too Many Requests' (HTTP 429) [basic] | `YFRateLimitError` | `YFRateLimitError` | `'Too Many Requests'` | `None` | `'Too Many Requests'` | `'AbC.dEf/gHi'` | sim |
| F-csrf. Texto 'Too Many Requests' (HTTP 429) [csrf] | `YFRateLimitError` | `YFRateLimitError` | `'Too Many Requests'` | `None` | `'Too Many Requests'` | `'AbC.dEf/gHi'` | sim |
| G1-basic. HTML <html lang="en"> (HTTP 200) [basic] | `'<html lang="en"><body>Oops</body></html>'` | `None` | `'<html lang="en"><body>Oops</body></html>'` | `None` | `'<html lang="en"><body>Oops</body></html>'` | `'AbC.dEf/gHi'` | sim |
| G1-csrf. HTML <html lang="en"> (HTTP 200) [csrf] | `'<html lang="en"><body>Oops</body></html>'` | `None` | `'<html lang="en"><body>Oops</body></html>'` | `None` | `'<html lang="en"><body>Oops</body></html>'` | `'AbC.dEf/gHi'` | sim |
| G2-basic. HTML <!DOCTYPE html> (HTTP 200) [basic] | `None` | `None` | `'<!DOCTYPE html><html><body>Oops</body></h...` | `None` | `'<!DOCTYPE html><html><body>Oops</body></h...` | `'AbC.dEf/gHi'` | sim |
| G2-csrf. HTML <!DOCTYPE html> (HTTP 200) [csrf] | `None` | `None` | `'<!DOCTYPE html><html><body>Oops</body></h...` | `None` | `'<!DOCTYPE html><html><body>Oops</body></h...` | `'AbC.dEf/gHi'` | sim |
| H-basic. Texto vazio (HTTP 200) [basic] | `''` | `None` | `''` | `None` | `''` | `'AbC.dEf/gHi'` | sim |
| H-csrf. Texto vazio (HTTP 200) [csrf] | `None` | `None` | `''` | `None` | `''` | `'AbC.dEf/gHi'` | sim |
| I-basic. Crumb válido AbC.dEf/gHi (HTTP 200) [basic] | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | **não** |
| I-csrf. Crumb válido AbC.dEf/gHi (HTTP 200) [csrf] | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | `'AbC.dEf/gHi'` | **não** |


# código de saída: 0
