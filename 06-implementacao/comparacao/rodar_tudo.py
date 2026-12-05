"""Roda toda a comparação versão original x nossa versão e salva as saídas brutas.

Uso (de qualquer pasta):
    python C:\\Users\\gabri\\comparacao\\rodar_tudo.py            # tudo
    python C:\\Users\\gabri\\comparacao\\rodar_tudo.py --sem-ticker  # pula tests/test_ticker.py (usa rede, demora)

Pré-requisito: o worktree da versão original em ..\\yfinance-original
    git -C C:\\Users\\gabri\\yfinance worktree add --detach ..\\yfinance-original 2492a85

Nada dentro dos repositórios é alterado: os testes são COPIADOS para
comparacao\\testes_copiados e o pytest roda com cwd = pasta da versão,
para que "import yfinance" carregue o yfinance daquela pasta.
"""
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
VERSOES = {
    "original": os.path.join(RAIZ, "yfinance-original"),
    "nossa": os.path.join(RAIZ, "yfinance"),
}
COPIAS = os.path.join(AQUI, "testes_copiados")
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}

IMPORT_ORIGINAL = "from yfinance.data import SingletonMeta, YfData, _is_valid_crumb\n"
IMPORT_ADAPTADO = (
    "from yfinance.data import SingletonMeta, YfData\n"
    "try:\n"
    "    from yfinance.data import _is_valid_crumb\n"
    "except ImportError:  # [comparacao] a versao original nao tem essa funcao\n"
    "    _is_valid_crumb = None\n"
)

CONFTEST = '''import os
import yfinance


def pytest_report_header(config):
    return f"[comparacao] yfinance importado de: {os.path.abspath(yfinance.__file__)}"
'''


def preparar_copias():
    """Copia os testes da nossa versão. Única adaptação: o import de
    _is_valid_crumb vira opcional, para o arquivo poder ser coletado na
    versão original (que não tem a função)."""
    os.makedirs(COPIAS, exist_ok=True)
    origem = os.path.join(VERSOES["nossa"], "tests")
    shutil.copy2(os.path.join(origem, "test_retry.py"), COPIAS)
    with open(os.path.join(origem, "test_cookie_crumb_degradation.py"), encoding="utf-8") as f:
        texto = f.read()
    if IMPORT_ORIGINAL not in texto:
        sys.exit("ERRO: linha de import esperada não encontrada em test_cookie_crumb_degradation.py")
    with open(os.path.join(COPIAS, "test_cookie_crumb_degradation.py"), "w", encoding="utf-8") as f:
        f.write(texto.replace(IMPORT_ORIGINAL, IMPORT_ADAPTADO))
    with open(os.path.join(COPIAS, "conftest.py"), "w", encoding="utf-8") as f:
        f.write(CONFTEST)


def rodar(nome_saida, comando, cwd):
    caminho = os.path.join(AQUI, nome_saida)
    print(f"-> {nome_saida}  (cwd={cwd})", flush=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(f"# cwd: {cwd}\n# comando: {subprocess.list2cmdline(comando)}\n\n")
        f.flush()
        proc = subprocess.run(comando, cwd=cwd, env=ENV, stdout=f, stderr=subprocess.STDOUT)
        f.write(f"\n# código de saída: {proc.returncode}\n")
    return proc.returncode


def main():
    sem_ticker = "--sem-ticker" in sys.argv
    for nome, pasta in VERSOES.items():
        if not os.path.isdir(os.path.join(pasta, "yfinance")):
            sys.exit(f"ERRO: versão '{nome}' não encontrada em {pasta}")
    preparar_copias()

    py = sys.executable
    pytest_base = [py, "-m", "pytest", "-p", "no:cacheprovider", "-v"]
    retry = os.path.join(COPIAS, "test_retry.py")
    cookie = os.path.join(COPIAS, "test_cookie_crumb_degradation.py")

    # Passo 3: cenários
    for nome, pasta in VERSOES.items():
        rodar(f"cenarios_{nome}.txt",
              [py, os.path.join(AQUI, "cenarios.py"), pasta, os.path.join(AQUI, f"cenarios_{nome}.json")],
              cwd=AQUI)
    rodar("tabela_cenarios.md",
          [py, os.path.join(AQUI, "comparar.py"),
           os.path.join(AQUI, "cenarios_original.json"), os.path.join(AQUI, "cenarios_nossa.json")],
          cwd=AQUI)

    # Passo 4: vermelho/verde
    for nome, pasta in VERSOES.items():
        rodar(f"vermelho_verde_{nome}.txt",
              pytest_base + ["--tb=short", retry, cookie + "::TestCrumbValidation"], cwd=pasta)

    # Passo 5: regressão
    for nome, pasta in VERSOES.items():
        alvos = [retry, cookie]
        if not sem_ticker:
            alvos.append(os.path.join("tests", "test_ticker.py"))
        rodar(f"regressao_{nome}.txt", pytest_base + ["--tb=line", "-rfE"] + alvos, cwd=pasta)


if __name__ == "__main__":
    main()
