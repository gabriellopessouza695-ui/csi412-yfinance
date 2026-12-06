# 3.2 Como o software evoluiu

> Responsável: Arthur. Datas e commits conferidos no histórico do Git do projeto.

## Acontecimentos relevantes

| Quando | Acontecimento | Evidência |
| --- | --- | --- |
| Mai/2017 | O Yahoo desliga a API de dados históricos. Ran Aroussi cria o `fix-yahoo-finance`, um remendo comunitário | Primeiro commit [`b71edb9`](https://github.com/ranaroussi/yfinance/commit/b71edb9) (21/05/2017); pacote [`fix-yahoo-finance`](https://pypi.org/project/fix-yahoo-finance/) no PyPI |
| Abr–Mai/2019 | Reescrita completa com a classe `Ticker` e troca do nome para `yfinance` | Commits [`7c1b299`](https://github.com/ranaroussi/yfinance/commit/7c1b299) "complete rewrite" (17/04/2019) e [`fecc94b`](https://github.com/ranaroussi/yfinance/commit/fecc94b) "renamed to yfinance" (26/05/2019) |
| Out/2022–Jan/2023 | Versão 0.2. Em dezembro o Yahoo passa a criptografar os dados da página, e a biblioteca precisa decifrá-los; em janeiro chega o price repair | PRs [#1117](https://github.com/ranaroussi/yfinance/pull/1117) (25/10/2022) e [#1238](https://github.com/ranaroussi/yfinance/pull/1238) (13/12/2022); commit [`8e5f098`](https://github.com/ranaroussi/yfinance/commit/8e5f098) "decode encrypted..." (18/12/2022); PR [#1289](https://github.com/ranaroussi/yfinance/pull/1289) (29/01/2023) |
| Set/2023 | Troca do sqlite3 pelo peewee no cache, para segurança em threads | Commit [`7d6d856`](https://github.com/ranaroussi/yfinance/commit/7d6d856) (03/09/2023); release [0.2.29](https://pypi.org/project/yfinance/0.2.29/) |
| 2025 | Onda de rate limit (HTTP 429); correção dos cookies com `curl_cffi` | Issue [#2422](https://github.com/ranaroussi/yfinance/issues/2422); PR [#2430](https://github.com/ranaroussi/yfinance/pull/2430) (02/05/2025) |
| 2026 | Versão 1.x; a 1.8.0 traz `BDay` no índice diário, que gera uma issue de desempenho | PR [#2962](https://github.com/ranaroussi/yfinance/pull/2962) (12/09/2026); release [1.8.0](https://pypi.org/project/yfinance/1.8.0/) (03/11/2026); issue [#3049](https://github.com/ranaroussi/yfinance/issues/3049) |

O marco de 2025 se liga à nossa proposta: a correção atacou a causa do bloqueio, mas a biblioteca continuou sem se recuperar sozinha.

## Como o projeto é desenvolvido

- Releases pequenas e frequentes, muitas vezes com versões beta e release candidates (como a 0.2.0rc1)
- Correções vindas da comunidade, por pull request
- Templates de issue pedindo código para reproduzir e log de debug
- Testes automatizados com `unittest` na pasta `tests/`
- Branch `dev` separada da `main`: as versões chegam à `main` por PRs vindos da `dev`, como o [#1117](https://github.com/ranaroussi/yfinance/pull/1117) e o [#1238](https://github.com/ranaroussi/yfinance/pull/1238)

## Relação com processos estudados

| Conceito | Onde aparece | Crítica |
| --- | --- | --- |
| Desenvolvimento incremental | Releases frequentes, cada uma com poucas mudanças | Muitos incrementos são reação a mudanças do Yahoo, e não planejamento |
| Reuso | Usa pandas, numpy, curl_cffi, peewee em vez de reinventar | Depender do `curl_cffi` trouxe problemas de instalação e de compatibilidade (issues #2449 e #2486) |
| Manifesto Ágil / XP | Responder a mudanças mais que seguir um plano; testes automatizados; releases pequenas | Não há iterações com prazo nem papéis definidos como no Scrum; os testes que dependem do Yahoo são instáveis (#2261) |
