# Software archaeology: yfinance

Trabalho prático de CSI412 Engenharia de Software I (UFOP, 2026/2).

## Integrantes

- Gabriel Souza Lopes
- Arthur Martins

## Software analisado

- **Projeto:** [yfinance](https://github.com/ranaroussi/yfinance)
- **Versão analisada:** 1.8.0
- **Linguagem:** Python
- **Licença:** Apache 2.0

O yfinance é uma biblioteca em Python que baixa dados do mercado financeiro do Yahoo Finance: preços históricos, dividendos, balanços e mais. Como o Yahoo não tem API oficial desde 2017, a biblioteca faz as requisições como se fosse um navegador.

## Objetivo do trabalho

Entender o yfinance como um engenheiro que entrasse hoje no projeto: o que ele faz, como evoluiu, quais são os requisitos e como o código está organizado. A partir disso, propor e implementar uma pequena evolução baseada em evidências reais do projeto.

## Resumo da evolução proposta

Quando o Yahoo bloqueia as requisições com erro 429 (Too Many Requests), o yfinance desiste na hora. E, em alguns casos, ainda guarda a mensagem de erro como se fosse o crumb (o token que o Yahoo exige), o que faz as próximas consultas falharem também.

Fizemos duas mudanças em `yfinance/data.py`:

1. **Retry com backoff exponencial e jitter** em `YfData.get()`: quando o Yahoo bloqueia, a biblioteca espera e tenta de novo, até 3 vezes.
2. **Validação do crumb antes de salvar** em `_get_crumb_basic()` e `_get_crumb_csrf()`: mensagem de erro, JSON de erro, HTML ou texto vazio não são mais guardados como crumb.

Evidências principais: issues abertas [#2486](https://github.com/ranaroussi/yfinance/issues/2486) e [#2495](https://github.com/ranaroussi/yfinance/issues/2495).

Detalhes em [`05-evolucao/`](05-evolucao/proposta.md) e [`06-implementacao/`](06-implementacao/implementacao.md).

## Como rodar a intervenção

Código no nosso fork: `https://github.com/gabriellopessouza695-ui/yfinance` (branch `feature/retry-rate-limit`, revisada pelo Arthur e mergeada na `main`).

Pull request: https://github.com/gabriellopessouza695-ui/yfinance/pull/1

```bash
git clone https://github.com/gabriellopessouza695-ui/yfinance.git
cd yfinance
pip install -e .
pip install pytest
python -m pytest tests/test_retry.py tests/test_cookie_crumb_degradation.py -v
```

Resultado esperado: 17 testes passando (5 de retry e 12 de crumb).

## Estrutura

| Pasta | Conteúdo | Seção do enunciado |
| --- | --- | --- |
| `01-discovery/` | O que é o software, personas e JTBD | 3.1 |
| `02-processo/` | Evolução do projeto e práticas de processo | 3.2 |
| `03-requisitos/` | Requisitos, histórias de usuário e cenários | 4 |
| `04-uml/` | Diagramas e correspondências com o código | 5 |
| `05-evolucao/` | Proposta, MVP e análise de impacto | 6 |
| `06-implementacao/` | Código, testes, comparação e evidências | 7 |
| `07-etica/` | Questões éticas | 8 |
| `08-ia/` | Registro do uso de IA (`ia.md`) | 9 |
| `apresentacao/` | Slides da apresentação ([`slides_yfinance.pdf`](apresentacao/slides_yfinance.pdf)) | 11 |
