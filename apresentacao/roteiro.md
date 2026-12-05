# Roteiro da apresentação (8 a 10 minutos)

Divisão sugerida: Arthur abre (software, processo, UML); Gabriel fecha (requisitos, evolução, implementação, ética, IA). Cada um precisa saber explicar a parte do outro.

| # | Tópico | Quem | Tempo | Mostrar |
| --- | --- | --- | --- | --- |
| 1 | Software e problema | Arthur | 45 s | README e `yf.Ticker("PETR4.SA").history()` rodando |
| 2 | Usuários e JTBD | Arthur | 30 s | As 2 personas |
| 3 | Processo de desenvolvimento | Arthur | 1 min | Linha do tempo e página de releases |
| 4 | Requisitos | Gabriel | 45 s | Tabela RF/RNF com evidências |
| 5 | Evidências | Gabriel | 45 s | Issues #2486 e #2495 abertas |
| 6 | UML | Arthur | 1 min | Diagrama de sequência e correspondências |
| 7 | Evolução identificada | Gabriel | 30 s | O 429 e o crumb contaminado |
| 8 | MVP | Gabriel | 30 s | O que entrou e o que ficou de fora |
| 9 | Análise de impacto | Gabriel | 30 s | Tabela de impacto e a limitação das 6 requisições |
| 10 | Implementação | Gabriel | 1 min 30 s | Código, testes, comparação original x nossa, PR |
| 11 | Ética | Gabriel | 45 s | As 2 questões |
| 12 | Uso de IA | Gabriel | 30 s | O que foi descartado e como verificamos |

## Falas principais (Gabriel)

**Evolução:** "Quando o Yahoo bloqueia com erro 429, o yfinance desiste na hora. E, olhando o código, vimos que ele guardava a resposta como crumb antes de conferir. Se viesse um erro, ele ficava salvo e as próximas consultas falhavam também. Isso aparece nas issues #2486 e #2495, que estão abertas."

**Implementação:** "Fizemos duas mudanças no `data.py`. Primeiro, o `get()`, que é por onde passa toda requisição, agora tenta de novo até 3 vezes, esperando cada vez mais, com um tempo aleatório para os usuários não voltarem todos juntos. Segundo, o crumb só é salvo depois de validado. Uma mudança limpa depois do erro, a outra impede que ele entre."

**Prova:** "Rodamos os mesmos cenários na versão original e na nossa. Na original, o bloqueio derruba a consulta e o erro fica salvo como crumb. Na nossa, a consulta se recupera e o erro é recusado. Nos testes da mudança, foram 17 aprovados na nossa versão e 23 falhas na original. E as falhas da suíte completa aparecem nas duas versões, então não vieram da nossa mudança."

**Limitação:** "Descobrimos que, com bloqueio constante, nossa versão faz 6 requisições antes de desistir, contra 2 da original, porque o `_make_request` já tenta de novo por dentro. Isso está no trabalho futuro."

## Perguntas prováveis

- **Por que não uma issue fechada por vocês?** Não fechamos as issues inteiras: o bloqueio depende do Yahoo. Tratamos dois defeitos relatados nelas: a falta de recuperação e o crumb contaminado.
- **O que é o crumb?** Um token que o Yahoo exige junto com o cookie. Como ele é reaproveitado, um crumb inválido salvo faz todas as consultas seguintes falharem.
- **Por que zerar o `self._crumb` no `get()`?** Para a próxima tentativa buscar um crumb novo.
- **O que é mock?** Um objeto falso no lugar da requisição real, para simular o 429 sem depender do Yahoo e sem sobrecarregar o servidor.
- **Por que não usar `tenacity`?** Seria uma dependência nova para todos os usuários por causa de 15 linhas.
- **Qual a diferença para o `YfConfig.network.retries`?** Ele trata falha de conexão (sem resposta); o nosso trata a resposta 429.
