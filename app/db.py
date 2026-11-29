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
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    cursor.close()
    conn.close()
