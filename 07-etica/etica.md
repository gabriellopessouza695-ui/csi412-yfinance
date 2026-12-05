# 8. Ética e responsabilidade

## 1. Uso de dados sem API oficial

**O problema.** O yfinance não é do Yahoo. Ele acessa endereços que não foram feitos para programas, imitando um navegador. O próprio README (linhas 22 a 24) avisa: "yfinance is **not** affiliated, endorsed, or vetted by Yahoo, Inc. [...] and is intended for research and educational purposes", e pede que o usuário consulte os termos de uso do Yahoo.

Mesmo assim, tem gente tomando decisão de investimento com esses dados. Se o Yahoo muda algo e a biblioteca devolve um dado errado ou incompleto, a pessoa pode perder dinheiro sem saber o motivo. Exemplos reais disso no projeto: a issue #2070, aberta, mostra que o "Adjusted Close" não bate com o retorno total exibido no Yahoo, e a #3049 mostra um efeito colateral de desempenho introduzido na 1.8.0.

**Responsabilidade do engenheiro.** Deixar claro que não é uma fonte oficial nem garantida, não vender a ferramenta como algo que ela não é, e avisar quando um dado pode estar incompleto, em vez de falhar em silêncio.

## 2. Não sobrecarregar o servidor de outra empresa

**O problema.** Um retry mal feito pode piorar a situação: se o programa tenta de novo sem parar, ele gera ainda mais requisições num servidor que já está pedindo para parar. Com milhares de usuários, isso vira uma carga real sobre a infraestrutura do Yahoo. O mantenedor do projeto chega a orientar, na discussion #2431, que os usuários parem de sobrecarregar o Yahoo.

Isso nos afetou diretamente: a nossa própria mudança é um retry.

**Responsabilidade do engenheiro.** Recuar em vez de insistir. Por isso:

- limitamos a 3 tentativas;
- a espera dobra a cada vez (backoff exponencial);
- somamos um tempo aleatório (jitter), para os clientes bloqueados não voltarem todos juntos;
- nos testes, usamos mock em vez de forçar bloqueios reais no Yahoo.

E fomos transparentes sobre uma limitação que descobrimos: com 429 constante, nossa versão faz 6 requisições antes de desistir, contra 2 da original. Reduzir isso está na lista de trabalho futuro.
