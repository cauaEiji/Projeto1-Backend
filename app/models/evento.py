CAMPOS = "e.id, e.usuario_id, u.nome AS autor, e.titulo, e.descricao, e.local, e.data, e.hora"
TABELAS = "eventos e JOIN usuarios u ON u.id = e.usuario_id"


class Evento:

    def __init__(self, conn):
        self._conn = conn
        self._cursor = conn.cursor(dictionary=True)

    def listar(self, nome="", data=None, usuario_id=None, limite=10, deslocamento=0):
        # pesquisa pelo título do evento ou pelo nome do autor
        where = "WHERE (e.titulo LIKE %s OR u.nome LIKE %s)"
        params = ["%" + nome + "%", "%" + nome + "%"]
        if data:
            where += " AND e.data = %s"
            params.append(data)
        if usuario_id:
            where += " AND e.usuario_id = %s"
            params.append(usuario_id)

        self._cursor.execute(f"SELECT COUNT(*) AS total FROM {TABELAS} {where}", tuple(params))
        total = self._cursor.fetchone()["total"]

        self._cursor.execute(
            f"SELECT {CAMPOS} FROM {TABELAS} {where} ORDER BY e.data, e.hora LIMIT %s OFFSET %s",
            tuple(params + [limite, deslocamento]),
        )
        eventos = [self._jsonify(e) for e in self._cursor.fetchall()]
        return eventos, total

    def buscar(self, evento_id):
        self._cursor.execute(f"SELECT {CAMPOS} FROM {TABELAS} WHERE e.id = %s", (evento_id,))
        evento = self._cursor.fetchone()
        return self._jsonify(evento) if evento else None

    def criar(self, usuario_id, titulo, descricao, local, data, hora):
        self._cursor.execute(
            "INSERT INTO eventos (usuario_id, titulo, descricao, local, data, hora) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (usuario_id, titulo, descricao, local, data, hora),
        )
        self._conn.commit()
        return self._cursor.lastrowid

    def excluir(self, evento_id):
        self._cursor.execute("DELETE FROM eventos WHERE id = %s", (evento_id,))
        self._conn.commit()

    # converte data (date) e hora (timedelta do MySQL) para texto
    def _jsonify(self, evento):
        evento["data"] = evento["data"].isoformat()
        if evento["hora"] is not None:
            minutos = int(evento["hora"].total_seconds()) // 60
            evento["hora"] = f"{minutos // 60:02d}:{minutos % 60:02d}"
        return evento
