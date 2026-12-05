# 3.2 Como o software evoluiu

> Responsável: Arthur. Rascunho com os marcos que já identificamos; falta colocar o link de cada evidência.

## Acontecimentos relevantes

| Quando | Acontecimento | Evidência (colar link) |
| --- | --- | --- |
| 2017 | O Yahoo desliga a API de dados históricos. Ran Aroussi cria o `fix-yahoo-finance`, um remendo comunitário | Página do pacote `fix-yahoo-finance` no PyPI |
| 2019 | Renomeado para `yfinance`, "por não ser mais apenas um fix"; ganha a classe `Ticker` | README antigo / releases 0.1.x |
| Dez/2022 a Jan/2023 | O Yahoo passa a criptografar os dados. Lançamento da 0.2: price repair, `history_metadata`, scraping 2x mais rápido | Releases 0.2.0rc1 e 0.2.0rc4 (#1117, #1238) |
| 2023 | Troca do sqlite3 pelo peewee no cache, para segurança em threads | Release 0.2.29 (#1675) |
| 2025 | Onda de rate limit; correção com `curl_cffi` (PR #2430) | Issue #2422, PR #2430 |
| 2026 | Versão 1.x; a 1.8.0 traz `BDay` no índice diário (#2962), que gera a issue #3049 de desempenho | Issue #3049 |

O marco de 2025 se liga à nossa proposta: a correção atacou a causa do bloqueio, mas a biblioteca continuou sem se recuperar sozinha.

## Como o projeto é desenvolvido

- Releases pequenas e frequentes (0.2.29, 0.2.30, 0.2.31b1...), muitas vezes com versões beta
- Correções vindas da comunidade, por pull request
- Templates de issue pedindo código para reproduzir e log de debug
- Testes automatizados com `unittest` na pasta `tests/`
- Branch `dev` separada da `main` (PRs "sync dev -> main")

## Relação com processos estudados

| Conceito | Onde aparece | Crítica |
| --- | --- | --- |
| Desenvolvimento incremental | Releases frequentes, cada uma com poucas mudanças | Muitos incrementos são reação a mudanças do Yahoo, e não planejamento |
| Reuso | Usa pandas, numpy, curl_cffi, peewee em vez de reinventar | Depender do `curl_cffi` trouxe problemas de instalação e de compatibilidade (issues #2449 e #2486) |
| Manifesto Ágil / XP | Responder a mudanças mais que seguir um plano; testes automatizados; releases pequenas | Não há iterações com prazo nem papéis definidos como no Scrum; os testes que dependem do Yahoo são instáveis (#2261) |
