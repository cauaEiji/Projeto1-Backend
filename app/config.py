import os
import secrets

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HOST = "127.0.0.1"
PORT = 5000

# Chave que assina o cookie de sessão. Nunca deve ficar fixa no código:
# se não vier da variável de ambiente, é gerada aleatoriamente a cada vez que o servidor sobe
# (nesse caso, reiniciar o servidor desloga todo mundo).
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# O modo debug permite executar código pelo navegador quando há erro: só liga com FLASK_DEBUG=1
DEBUG = os.environ.get("FLASK_DEBUG") == "1"

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("DB_PORT", "3307"))
DB_USER = os.environ.get("DB_USER", "app")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "app")
DB_NAME = os.environ.get("DB_NAME", "agenda_eventos")
