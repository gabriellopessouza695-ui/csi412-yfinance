"""Roda os cenários de comparação contra UMA versão do yfinance, sem rede.

Uso:
    python cenarios.py <pasta_da_versao> [saida.json]

<pasta_da_versao> é a raiz do repositório (a pasta que contém yfinance/).
Nenhuma requisição real é feita: a sessão HTTP é trocada por mocks.
"""
import contextlib
import json
import os
import sys
from unittest import mock

PASTA = os.path.abspath(sys.argv[1])
SAIDA_JSON = sys.argv[2] if len(sys.argv) > 2 else None

# Importa o yfinance DA PASTA INFORMADA (antes de qualquer instalação editável).
sys.path.insert(0, PASTA)
import yfinance  # noqa: E402

ORIGEM = os.path.abspath(yfinance.__file__)
if not ORIGEM.startswith(PASTA + os.sep):
    sys.exit(f"ERRO: yfinance importado de {ORIGEM}, esperado dentro de {PASTA}")

from yfinance import data as yfdata  # noqa: E402
from yfinance.config import YfConfig  # noqa: E402
from yfinance.data import SingletonMeta, YfData  # noqa: E402
from yfinance.exceptions import YFRateLimitError  # noqa: E402

URL_DADOS = "https://query2.finance.yahoo.com/v8/finance/chart/AAPL"
URL_CRUMB = "https://query1.finance.yahoo.com/v1/test/getcrumb"
CRUMB_OK = "AbC.dEf/gHi"
JSON_2495 = ('{"finance":{"result":null,"error":'
             '{"code":"Unauthorized","description":"Invalid Cookie"}}}')


def resposta(status, text="", url=URL_DADOS):
    r = mock.MagicMock()
    r.status_code = status
    r.text = text
    r.content = text.encode()
    r.url = url
    r.json.return_value = {}
    return r


def curto(valor, n=45):
    s = repr(valor)
    return s if len(s) <= n else s[: n - 3] + "..."


@contextlib.contextmanager
def ambiente_isolado():
    """Instância nova do singleton, sem cookie real, sem rede, sem sleep real."""
    retries_antes = YfConfig.network.retries
    YfConfig.network.retries = 0
    SingletonMeta._instances.pop(YfData, None)
    with contextlib.ExitStack() as pilha:
        pilha.enter_context(mock.patch.object(YfData, "_load_cookie_curlCffi", return_value=False))
        pilha.enter_context(mock.patch.object(YfData, "_save_cookie_curlCffi", return_value=False))
        pilha.enter_context(mock.patch.object(YfData, "_get_cookie_basic", return_value=True))
        pilha.enter_context(mock.patch.object(YfData, "_get_cookie_csrf", return_value=True))
        sleep = pilha.enter_context(mock.patch.object(yfdata._time, "sleep"))
        dados = YfData()
        dados._cookie = None
        dados._crumb = None
        try:
            yield dados, sleep
        finally:
            SingletonMeta._instances.pop(YfData, None)
            YfConfig.network.retries = retries_antes


def chamar_get(dados):
    """Chama YfData.get(url) SEM max_retries (assinatura comum às duas versões)."""
    try:
        r = dados.get(URL_DADOS)
        return f"status {r.status_code}"
    except Exception as e:  # registra a exceção em vez de parar
        return type(e).__name__


# ---------------------------------------------------------------------------
# Retry, nível 1: HTTP simulado. Roda a pilha real (get -> _make_request ->
# busca de crumb); só session.get é falso.
# ---------------------------------------------------------------------------
RETRY_HTTP = {
    "A": ("Yahoo responde 429, 429 e depois 200", [429, 429, 200], []),
    "B": ("Yahoo responde sempre 429", [429], []),
    "C": ("getcrumb responde 429 (YFRateLimitError) e depois dados 200", [200],
          [resposta(429, "Too Many Requests", URL_CRUMB)]),
    "D": ("Yahoo responde 200 de primeira", [200], []),
}


def cenario_retry_http(status_dados, respostas_crumb):
    status_dados = list(status_dados)
    respostas_crumb = list(respostas_crumb)
    cont = {"dados": 0, "crumb": 0}
    crumbs_enviados = []

    def falso_get(url=None, **kwargs):
        if "getcrumb" in url:
            cont["crumb"] += 1
            if respostas_crumb:
                return respostas_crumb.pop(0)
            return resposta(200, CRUMB_OK, url)
        cont["dados"] += 1
        crumbs_enviados.append((kwargs.get("params") or {}).get("crumb"))
        # o último status da lista se repete
        status = status_dados.pop(0) if len(status_dados) > 1 else status_dados[0]
        return resposta(status, "{}")

    with ambiente_isolado() as (dados, sleep):
        dados._session.get = mock.MagicMock(side_effect=falso_get)
        resultado = chamar_get(dados)
        reg = {
            "resultado": resultado,
            "req_dados": cont["dados"],
            "req_crumb": cont["crumb"],
            "sleeps": sleep.call_count,
            "crumb_final": dados._crumb,
        }
        # Chamada seguinte (Yahoo já normal): qual crumb é enviado?
        status_dados[:] = [200]
        crumbs_enviados.clear()
        chamar_get(dados)
        reg["crumb_proxima_chamada"] = crumbs_enviados[0] if crumbs_enviados else None
    return reg


# ---------------------------------------------------------------------------
# Retry, nível 2: _make_request mockado (mesma técnica de tests/test_retry.py).
# ---------------------------------------------------------------------------
RETRY_MOCK = {
    "A": ("_make_request devolve 429, 429, 200", [resposta(429), resposta(429), resposta(200)]),
    "B": ("_make_request devolve sempre 429", "sempre429"),
    "C": ("_make_request lança YFRateLimitError, depois 200", [YFRateLimitError(), resposta(200)]),
    "D": ("_make_request devolve 200", [resposta(200)]),
}


def cenario_retry_mock(efeito):
    with ambiente_isolado() as (dados, sleep):
        if efeito == "sempre429":
            patch = mock.patch.object(YfData, "_make_request", return_value=resposta(429))
        else:
            patch = mock.patch.object(YfData, "_make_request", side_effect=list(efeito))
        with patch as mr:
            resultado = chamar_get(dados)
            return {"resultado": resultado, "req_dados": mr.call_count, "sleeps": sleep.call_count}


# ---------------------------------------------------------------------------
# Crumb: chama _get_crumb_basic / _get_crumb_csrf direto.
# 1a chamada recebe a resposta do cenário; a 2a recebe um crumb válido,
# para mostrar se o valor salvo na 1a é reaproveitado.
# ---------------------------------------------------------------------------
CRUMB = {
    "E": ("JSON de erro da #2495 (HTTP 401)", 401, JSON_2495),
    "F": ("Texto 'Too Many Requests' (HTTP 429)", 429, "Too Many Requests"),
    "G1": ("HTML <html lang=\"en\"> (HTTP 200)", 200, '<html lang="en"><body>Oops</body></html>'),
    "G2": ("HTML <!DOCTYPE html> (HTTP 200)", 200, "<!DOCTYPE html><html><body>Oops</body></html>"),
    "H": ("Texto vazio (HTTP 200)", 200, ""),
    "I": ("Crumb válido AbC.dEf/gHi (HTTP 200)", 200, CRUMB_OK),
}


def chamar_crumb(metodo):
    try:
        return curto(metodo())
    except Exception as e:
        return type(e).__name__


def cenario_crumb(estrategia, status, texto):
    with ambiente_isolado() as (dados, _sleep):
        dados._session.get = mock.MagicMock(
            side_effect=[resposta(status, texto, URL_CRUMB), resposta(200, CRUMB_OK, URL_CRUMB)])
        metodo = getattr(dados, f"_get_crumb_{estrategia}")
        reg = {"retorno": chamar_crumb(metodo), "crumb_salvo": curto(dados._crumb)}
        reg["retorno_2a_chamada"] = chamar_crumb(metodo)
        reg["req_getcrumb"] = dados._session.get.call_count
    return reg


def main():
    resultado = {"pasta": PASTA, "yfinance_importado_de": ORIGEM,
                 "retry_http": {}, "retry_mock": {}, "crumb": {}}
    print(f"Versão testada: {PASTA}")
    print(f"yfinance importado de: {ORIGEM}\n")

    print("== Retry, nível 1: HTTP simulado (pilha real, só session.get é falso) ==")
    for k, (desc, st, cr) in RETRY_HTTP.items():
        reg = cenario_retry_http(st, cr)
        resultado["retry_http"][k] = {"descricao": desc, **reg}
        print(f"{k}. {desc}")
        print(f"   resultado={reg['resultado']} | requisições de dados={reg['req_dados']} | "
              f"requisições getcrumb={reg['req_crumb']} | sleeps={reg['sleeps']}")
        print(f"   self._crumb ao final={reg['crumb_final']!r} | "
              f"crumb enviado na chamada seguinte={reg['crumb_proxima_chamada']!r}")

    print("\n== Retry, nível 2: _make_request mockado (como tests/test_retry.py) ==")
    for k, (desc, ef) in RETRY_MOCK.items():
        reg = cenario_retry_mock(ef)
        resultado["retry_mock"][k] = {"descricao": desc, **reg}
        print(f"{k}. {desc}")
        print(f"   resultado={reg['resultado']} | chamadas a _make_request={reg['req_dados']} | "
              f"sleeps={reg['sleeps']}")

    print("\n== Crumb (chamada direta a _get_crumb_basic / _get_crumb_csrf) ==")
    for k, (desc, st, txt) in CRUMB.items():
        print(f"{k}. {desc}")
        for estrategia in ("basic", "csrf"):
            reg = cenario_crumb(estrategia, st, txt)
            resultado["crumb"][f"{k}-{estrategia}"] = {"descricao": desc, "estrategia": estrategia, **reg}
            print(f"   {estrategia:5}: retorno={reg['retorno']} | self._crumb={reg['crumb_salvo']} | "
                  f"2a chamada={reg['retorno_2a_chamada']} | getcrumb chamado {reg['req_getcrumb']}x")

    if SAIDA_JSON:
        with open(SAIDA_JSON, "w", encoding="utf-8") as f:
            json.dump(resultado, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
