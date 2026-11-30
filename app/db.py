import mysql.connector
from flask import current_app, g

from app import config


def conectar():
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )


# uma conexão por requisição, guardada no "g" do Flask
def get_db():
    if "db" not in g:
        current_app.logger.info("Conectando ao banco de dados...")
        g.db = conectar()
    return g.db


# chamada automaticamente no fim de cada requisição (teardown_appcontext)
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        current_app.logger.info("Desconectando do banco de dados...")
        db.close()


def init_db():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id        INT AUTO_INCREMENT PRIMARY KEY,
            nome      VARCHAR(100) NOT NULL,
            email     VARCHAR(150) NOT NULL UNIQUE,
            senha     VARCHAR(60)  NOT NULL,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS eventos (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            usuario_id INT NOT NULL,
            titulo     VARCHAR(150) NOT NULL,
            descricao  TEXT,
            local      VARCHAR(120) NOT NULL,
            data       DATE NOT NULL,
            hora       TIME,
            criado_em  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
            INDEX idx_eventos_data (data),
            INDEX idx_eventos_titulo (titulo)
        )
    ''')

    atualizar_banco_antigo(cursor)

    conn.commit()
    cursor.close()
    conn.close()


# O "CREATE TABLE IF NOT EXISTS" não altera tabelas que já existem.
# Bancos criados no Projeto 1 não têm a coluna "senha" nem os índices,
# então aqui adicionamos o que estiver faltando.
def atualizar_banco_antigo(cursor):
    cursor.execute(
        "SELECT COUNT(*) FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'usuarios' AND COLUMN_NAME = 'senha'"
    )
    if cursor.fetchone()[0] == 0:
        # usuários antigos ficam com senha vazia e não conseguem fazer login
        cursor.execute("ALTER TABLE usuarios ADD COLUMN senha VARCHAR(60) NOT NULL DEFAULT '' AFTER email")

    for nome, coluna in (("idx_eventos_data", "data"), ("idx_eventos_titulo", "titulo")):
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.STATISTICS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'eventos' AND INDEX_NAME = %s",
            (nome,),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"CREATE INDEX {nome} ON eventos ({coluna})")
