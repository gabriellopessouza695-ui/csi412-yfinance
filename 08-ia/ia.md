# 9. Uso de inteligência artificial

## Ferramentas

| Ferramenta | Para quê |
| --- | --- |
| Claude (chat, claude.ai) | Escolher o projeto, entender o código, pesquisar issues, explicar conceitos, revisar textos, montar o roteiro |
| Claude Code | Analisar pontos frágeis no código, implementar a validação do crumb, comparar a versão original com a nossa |

## Objetivos

- Escolher um software livre de mercado financeiro que atendesse às regras do trabalho
- Entender a arquitetura do yfinance e o fluxo de uma requisição
- Encontrar evidências (issues, releases, discussões)
- Ajudar a escrever e entender o código e os testes
- Revisar a documentação

## Principais prompts

1. "Analise o projeto [enunciado] e sugira softwares livres em Python ou Java voltados ao mercado de ações que cumpram as regras."
2. "Qual issue seria mais fácil e ao mesmo tempo relevante para resolver em dupla?"
3. "Explique linha por linha o código que alocamos no `get()`."
4. Para o Claude Code: análise de pontos frágeis ligados às issues #2486 e #2495, citando arquivo e linha, sem alterar arquivos.
5. Para o Claude Code: "Implemente somente a validação do crumb antes de salvar [...] Não faça commit."
6. Para o Claude Code: comparar a versão original (commit `2492a85`) com a nossa nos mesmos cenários e gerar um relatório.

## Resultados usados

- Escolha do yfinance e a ideia do retry com backoff exponencial e jitter
- Estrutura do retry no `get()` e os 5 testes de `test_retry.py`
- Proposta 1 do Claude Code (validar o crumb antes de salvar), escolhida entre 5 alternativas
- Os scripts de comparação entre a versão original e a nossa
- Revisão e organização dos textos

## Resultados descartados ou corrigidos

| O que a IA disse | O que verificamos | Como |
| --- | --- | --- |
| Usar `logger.warning(...)` | Não existe `logger` em `data.py`; o projeto usa `utils.get_yf_logger()` | Erro no editor e busca no arquivo |
| `raise YFRateLimitError("mensagem")` | O projeto sempre lança sem mensagem: `raise YFRateLimitError()` | Busca por `YFRateLimitError` no arquivo |
| As issues #2422 e #2480 estavam abertas | Estavam fechadas | Abrimos as issues no GitHub |
| O `except` do `get()` capturava o 429 da busca do crumb | O `_make_request()` já absorve esse erro; o que chega ao `get()` é o 429 da requisição de dados | Leitura do `_make_request()` feita com o Claude Code |
| Sugestões de issues novas (como a #3009, sobre pandas) | Descartadas por não terem relação com o nosso tema | Decisão nossa, para manter a proposta coerente |

## Como verificamos

- **Código:** conferimos cada trecho citado no VS Code, pelo Source Control e com `git diff 2492a85 -- yfinance/data.py`.
- **Testes:** rodamos os testes nós mesmos e fizemos o teste de quebrar de propósito: alterar uma regra da validação e ver qual teste falha.
- **Comparação:** rodamos os mesmos cenários na versão original e na nossa.
- **Issues e releases:** abrimos cada link no GitHub e conferimos status e data.
- **Suíte completa:** as falhas foram rodadas também na versão original para confirmar que não vinham da nossa mudança.
