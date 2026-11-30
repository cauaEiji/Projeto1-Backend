class Usuario:

    def __init__(self, conn):
        self._conn = conn
        self._cursor = conn.cursor(dictionary=True)

    def criar(self, nome, email, senha_hash):
        self._cursor.execute(
            "INSERT INTO usuarios (nome, email, senha) VALUES (%s, %s, %s)",
            (nome, email, senha_hash),
        )
        self._conn.commit()
        return self._cursor.lastrowid

    # dados do próprio usuário logado (inclui o email)
    def buscar(self, usuario_id):
        self._cursor.execute("SELECT id, nome, email FROM usuarios WHERE id = %s", (usuario_id,))
        return self._cursor.fetchone()

    # perfil público: sem email, para não expor dados pessoais
    def buscar_publico(self, usuario_id):
        self._cursor.execute("SELECT id, nome FROM usuarios WHERE id = %s", (usuario_id,))
        return self._cursor.fetchone()

    # traz também o hash da senha, usado só no login
    def buscar_por_email(self, email):
        self._cursor.execute("SELECT id, nome, email, senha FROM usuarios WHERE email = %s", (email,))
        return self._cursor.fetchone()

    # lista pública: sem email
    def listar(self, nome=""):
        self._cursor.execute(
            "SELECT id, nome FROM usuarios WHERE nome LIKE %s ORDER BY nome",
            ("%" + nome + "%",),
        )
        return self._cursor.fetchall()
