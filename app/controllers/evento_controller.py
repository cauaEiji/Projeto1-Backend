from flask import Blueprint, current_app, jsonify, session
from flask_pydantic import validate

from app.db import get_db
from app.models.evento import Evento
from app.pydantic_models.evento import EventoCreate, EventoQuery
from app.seguranca import login_obrigatorio

bp = Blueprint("eventos", __name__, url_prefix="/api/eventos")


# GET /api/eventos?nome=&data=AAAA-MM-DD&usuario_id=&page=&per_page=
@bp.get("")
@validate()
def listar(query: EventoQuery):
    eventos, total = Evento(get_db()).listar(
        nome=query.nome.strip(),
        data=query.data,
        usuario_id=query.usuario_id,
        limite=query.per_page,
        deslocamento=(query.page - 1) * query.per_page,
    )
    return jsonify(
        items=eventos,
        page=query.page,
        per_page=query.per_page,
        total=total,
        total_pages=(total + query.per_page - 1) // query.per_page,
    ), 200


# GET /api/eventos/<id>
@bp.get("/<int:evento_id>")
def obter(evento_id):
    evento = Evento(get_db()).buscar(evento_id)
    if not evento:
        return jsonify(erro="evento não encontrado"), 404
    return jsonify(evento), 200


# POST /api/eventos  {titulo, local, data, hora, descricao}  (só usuário logado)
@bp.post("")
@login_obrigatorio
@validate()
def criar(body: EventoCreate):
    model = Evento(get_db())
    evento_id = model.criar(
        session["usuario_id"], body.titulo, body.descricao or None, body.local, body.data, body.hora
    )
    current_app.logger.info(f"Evento {evento_id} criado pelo usuário {session['usuario_id']}")
    return jsonify(model.buscar(evento_id)), 201


# DELETE /api/eventos/<id>  (só o autor do evento pode excluir)
@bp.delete("/<int:evento_id>")
@login_obrigatorio
def excluir(evento_id):
    model = Evento(get_db())
    evento = model.buscar(evento_id)
    if not evento:
        return jsonify(erro="evento não encontrado"), 404
    if evento["usuario_id"] != session["usuario_id"]:
        return jsonify(erro="você só pode excluir os seus eventos"), 403

    model.excluir(evento_id)
    current_app.logger.info(f"Evento {evento_id} excluído pelo usuário {session['usuario_id']}")
    return jsonify(mensagem="evento excluído"), 200
