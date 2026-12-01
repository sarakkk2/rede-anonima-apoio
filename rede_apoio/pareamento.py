
import sqlite3
import uuid

from banco import conectar


def entrar_na_fila(sessao_id, usuario_id, tipo):
    if tipo not in ("estudante", "ouvinte"):
        return None

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")
        cursor = conexao.cursor()

        # Verificar se a pessoa já está cadastrada
        cursor.execute("""
            SELECT status, sala_id
            FROM participantes
            WHERE sessao_id = ?
        """, (sessao_id,))

        atual = cursor.fetchone()

        if atual:
            conexao.commit()
            return atual[1] if atual[0] == "conectado" else None

        # Procurar alguém do perfil oposto
        outro_tipo = (
            "ouvinte" if tipo == "estudante"
            else "estudante"
        )

        cursor.execute("""
            SELECT sessao_id, usuario_id
            FROM participantes
            WHERE tipo = ? AND status = 'aguardando'
            ORDER BY criado_em
            LIMIT 1
        """, (outro_tipo,))

        parceiro = cursor.fetchone()

        if parceiro:
            sala_id = str(uuid.uuid4())[:12]

            cursor.execute("""
                INSERT INTO salas (sala_id)
                VALUES (?)
            """, (sala_id,))

            cursor.execute("""
                UPDATE participantes
                SET status = 'conectado', sala_id = ?
                WHERE sessao_id IN (?, ?)
            """, (sala_id, sessao_id, parceiro[0]))

            conexao.commit()
            return sala_id

        # Se não encontrou parceiro, entra na fila
        cursor.execute("""
            INSERT INTO participantes
            (sessao_id, usuario_id, tipo, status)
            VALUES (?, ?, ?, 'aguardando')
        """, (sessao_id, usuario_id, tipo))

        conexao.commit()
        return None

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def consultar_pareamento(sessao_id):
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT status, sala_id
            FROM participantes
            WHERE sessao_id = ?
        """, (sessao_id,))

        resultado = cursor.fetchone()

        if resultado:
            return resultado[0], resultado[1]

        return "inativo", None


def sair_da_fila(sessao_id):
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            DELETE FROM participantes
            WHERE sessao_id = ? AND status = 'aguardando'
        """, (sessao_id,))

        conexao.commit()
