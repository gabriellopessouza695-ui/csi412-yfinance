# Evidências da implementação (PR #1)

Prints do terminal e do GitHub, em ordem. Todos se referem ao fork https://github.com/gabriellopessouza695-ui/yfinance e ao PR #1.

## Testes

| Print | O que mostra |
| --- | --- |
| [`01_testes_nossa_versao.png`](01_testes_nossa_versao.png) | Os 17 testes da mudança passando na `main` do fork, depois do merge (`995d419`) |
| [`02_testes_versao_original.png`](02_testes_versao_original.png) | Os testes de retry rodados na versão original (`2492a85`): o do 200 de primeira passa (o caso normal não mudou) e os 4 de retry falham, porque lá não existe nova tentativa |

## Código

| Print | O que mostra |
| --- | --- |
| [`03_diff_data_py.png`](03_diff_data_py.png) | O `data.py` comparado com a versão original e as linhas de `_is_valid_crumb` e `max_retries` |
| [`04_historico_git.png`](04_historico_git.png) | Os commits da branch `feature/retry-rate-limit` até o merge na `main` |

## Fluxo no GitHub

| Print | O que mostra |
| --- | --- |
| [`05_pr_mergeado.png`](05_pr_mergeado.png) | O PR #1 com a descrição e o status "Merged" |
| [`06_pr_arquivos_alterados.png`](06_pr_arquivos_alterados.png) | A aba "Files changed": `data.py` e os dois arquivos de teste |
| [`07_revisao_arthur.png`](07_revisao_arthur.png) | O comentário de revisão do Arthur sobre o teste do backoff |
| [`08_commit_correcao.png`](08_commit_correcao.png) | O commit `c466e6d`, que atendeu à revisão |
| [`09_aprovacao_arthur.png`](09_aprovacao_arthur.png) | A aprovação do Arthur antes do merge |

As saídas completas da comparação entre a versão original e a nossa, em texto, estão em [`../comparacao/`](../comparacao/).
