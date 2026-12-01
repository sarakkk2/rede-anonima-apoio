
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path(__file__).parent / "apoio.db"


def conectar():
    return sqlite3.connect(
        CAMINHO_BANCO,
        timeout=15
    )


def criar_tabelas():
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS participantes (
                sessao_id TEXT PRIMARY KEY,
                usuario_id TEXT NOT NULL,
                tipo TEXT NOT NULL,
                status TEXT NOT NULL,
                sala_id TEXT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS salas (
                sala_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'ativa',
                criada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sala_id TEXT NOT NULL,
                remetente TEXT NOT NULL,
                mensagem TEXT NOT NULL,
                enviada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sala_id) REFERENCES salas(sala_id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_participantes_fila
            ON participantes(status, tipo)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_mensagens_sala
            ON mensagens(sala_id)
        """)

        conexao.commit()


def limpar_sessao(sessao_id):
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT sala_id FROM participantes
            WHERE sessao_id = ?
        """, (sessao_id,))

        resultado = cursor.fetchone()

        if resultado and resultado[0]:
            sala_id = resultado[0]

            cursor.execute(
                "DELETE FROM mensagens WHERE sala_id = ?",
                (sala_id,)
            )

            cursor.execute(
                "DELETE FROM participantes WHERE sala_id = ?",
                (sala_id,)
            )

            cursor.execute(
                "DELETE FROM salas WHERE sala_id = ?",
                (sala_id,)
            )
        else:
            cursor.execute(
                "DELETE FROM participantes WHERE sessao_id = ?",
                (sessao_id,)
            )

        conexao.commit()
