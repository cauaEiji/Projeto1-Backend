from functools import wraps

from flask import jsonify, session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Rate limiter: limita requisições por IP (proteção contra força bruta / DDoS)
limiter = Limiter(
    get_remote_address,
    default_limits=["200 per minute"],
    storage_uri="memory://",
)


# controle de permissão: só usuários logados acessam a rota
def login_obrigatorio(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "usuario_id" not in session:
            return jsonify(erro="faça login para continuar"), 401
        return func(*args, **kwargs)
    return wrapper
