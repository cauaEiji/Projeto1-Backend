import logging

from flask import Flask, jsonify
from flask_pydantic.exceptions import ValidationError
from werkzeug.exceptions import HTTPException

from app import config
from app.db import close_db, init_db
from app.seguranca import limiter


def create_app():
    app = Flask(__name__, static_folder=f"{config.BASE_DIR}/static", static_url_path="")
    app.logger.setLevel(logging.INFO)
    app.json.ensure_ascii = False

    app.config.update(
        SECRET_KEY=config.SECRET_KEY,
        SESSION_COOKIE_HTTPONLY=True,    # o JavaScript não lê o cookie de sessão (XSS)
        SESSION_COOKIE_SAMESITE="Lax",   # cookie não vai em requisições de outros sites (CSRF)
        FLASK_PYDANTIC_VALIDATION_ERROR_RAISE=True,
    )

    init_db()
    app.teardown_appcontext(close_db)
    limiter.init_app(app)

    from app.controllers import evento_controller, sessao_controller, usuario_controller
    app.register_blueprint(sessao_controller.bp)
    app.register_blueprint(usuario_controller.bp)
    app.register_blueprint(evento_controller.bp)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/login")
    def pagina_login():
        return app.send_static_file("login.html")

    @app.get("/cadastro")
    def pagina_cadastro():
        return app.send_static_file("cadastro.html")

    # erros de validação do Pydantic -> {"erro": "campo: mensagem; ..."}
    @app.errorhandler(ValidationError)
    def handle_validation(e):
        erros = (e.body_params or []) + (e.query_params or []) + (e.path_params or [])
        mensagens = []
        for erro in erros:
            campo = ".".join(str(parte) for parte in erro["loc"])
            msg = erro["msg"].removeprefix("Value error, ")
            mensagens.append(f"{campo}: {msg}" if campo else msg)
        return jsonify(erro="; ".join(mensagens)), 400

    # qualquer outro erro vira JSON e fica registrado no log
    @app.errorhandler(Exception)
    def handle_exception(e):
        app.logger.error(f"Ocorreu um erro: {e}")
        if isinstance(e, HTTPException):
            return jsonify(erro=e.description), e.code
        return jsonify(erro="erro interno no servidor"), 500

    return app
