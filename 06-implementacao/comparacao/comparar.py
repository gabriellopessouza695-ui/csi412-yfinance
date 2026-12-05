"""Gera tabelas Markdown lado a lado a partir dos JSON de cenarios.py.

Uso:
    python comparar.py cenarios_original.json cenarios_nossa.json
"""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    ORIG = json.load(f)
with open(sys.argv[2], encoding="utf-8") as f:
    NOSSA = json.load(f)


def cel(v):
    return str(v).replace("|", "\\|")


def tabela(titulo, secao, colunas):
    print(f"### {titulo}\n")
    cab = ["Cenário"]
    for rotulo, _ in colunas:
        cab += [f"{rotulo} (original)", f"{rotulo} (nossa)"]
    cab.append("Mudou?")
    print("| " + " | ".join(cab) + " |")
    print("|" + " --- |" * len(cab))
    for chave, o in ORIG[secao].items():
        n = NOSSA[secao][chave]
        linha = [f"{chave}. {o['descricao']}" + (f" [{o['estrategia']}]" if "estrategia" in o else "")]
        mudou = False
        for _, campo in colunas:
            linha += [f"`{cel(o[campo])}`", f"`{cel(n[campo])}`"]
            mudou |= o[campo] != n[campo]
        linha.append("sim" if mudou else "**não**")
        print("| " + " | ".join(linha) + " |")
    print()


tabela("Retry, nível 1: HTTP simulado", "retry_http", [
    ("Resultado", "resultado"), ("Req. dados", "req_dados"), ("Sleeps", "sleeps"),
    ("self._crumb final", "crumb_final"), ("Crumb na chamada seguinte", "crumb_proxima_chamada")])
tabela("Retry, nível 2: _make_request mockado", "retry_mock", [
    ("Resultado", "resultado"), ("Chamadas", "req_dados"), ("Sleeps", "sleeps")])
tabela("Crumb", "crumb", [
    ("Retorno", "retorno"), ("self._crumb", "crumb_salvo"), ("2ª chamada", "retorno_2a_chamada")])
