import bcrypt
from flask import Blueprint, current_app, jsonify, session
from flask_pydantic import validate

from app.db import get_db
from app.models.usuario import Usuario
from app.pydantic_models.usuario import UsuarioLogin
from app.seguranca import limiter, login_obrigatorio

bp = Blueprint("sessao", __name__, url_prefix="/api/sessao")


# GET /api/sessao  -> usuário logado
@bp.get("")
@login_obrigatorio
def usuario_logado():
    usuario = Usuario(get_db()).buscar(session["usuario_id"])
    if not usuario:
        session.clear()
        return jsonify(erro="faça login para continuar"), 401
    return jsonify(usuario), 200


# POST /api/sessao  {email, senha}  -> login
@bp.post("")
@limiter.limit("5 per minute")
@validate()
def login(body: UsuarioLogin):
    usuario = Usuario(get_db()).buscar_por_email(body.email)
    # usuários antigos (sem senha cadastrada) têm senha vazia: o bcrypt daria erro com ""
    if not usuario or not usuario["senha"] or not bcrypt.checkpw(body.senha.encode(), usuario["senha"].encode()):
        current_app.logger.warning(f"Tentativa de login inválida para {body.email}")
        return jsonify(erro="email ou senha inválidos"), 401

    session.clear()
    session["usuario_id"] = usuario["id"]
    current_app.logger.info(f"Usuário {usuario['id']} fez login")
    del usuario["senha"]
    return jsonify(usuario), 200


# DELETE /api/sessao  -> logout
@bp.delete("")
def logout():
    session.clear()
    return jsonify(mensagem="logout realizado"), 200
