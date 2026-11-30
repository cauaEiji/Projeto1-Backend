import bcrypt
from flask import Blueprint, current_app, jsonify, session
from flask_pydantic import validate

from app.db import get_db
from app.models.evento import Evento
from app.models.usuario import Usuario
from app.pydantic_models.usuario import UsuarioCreate, UsuarioQuery

bp = Blueprint("usuarios", __name__, url_prefix="/api/usuarios")


# GET /api/usuarios?nome=
@bp.get("")
@validate()
def listar(query: UsuarioQuery):
    usuarios = Usuario(get_db()).listar(query.nome.strip())
    return jsonify(usuarios), 200


# GET /api/usuarios/<id>  -> perfil
@bp.get("/<int:usuario_id>")
def perfil(usuario_id):
    usuario = Usuario(get_db()).buscar_publico(usuario_id)
    if not usuario:
        return jsonify(erro="usuário não encontrado"), 404
    _, usuario["total_eventos"] = Evento(get_db()).listar(usuario_id=usuario_id, limite=1)
    return jsonify(usuario), 200


# POST /api/usuarios  {nome, email, senha}  -> cadastro (já entra logado)
@bp.post("")
@validate()
def cadastrar(body: UsuarioCreate):
    model = Usuario(get_db())
    if model.buscar_por_email(body.email):
        return jsonify(erro="email já cadastrado"), 409

    # a senha é salva como hash (bcrypt), nunca em texto puro
    senha_hash = bcrypt.hashpw(body.senha.encode(), bcrypt.gensalt()).decode()
    usuario_id = model.criar(body.nome, body.email, senha_hash)
    current_app.logger.info(f"Novo usuário cadastrado: {usuario_id}")

    session.clear()
    session["usuario_id"] = usuario_id
    return jsonify(model.buscar(usuario_id)), 201
