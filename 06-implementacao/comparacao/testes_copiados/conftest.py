import os
import yfinance


def pytest_report_header(config):
    return f"[comparacao] yfinance importado de: {os.path.abspath(yfinance.__file__)}"
