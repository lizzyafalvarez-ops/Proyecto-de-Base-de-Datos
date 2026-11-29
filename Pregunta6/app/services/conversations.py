"""Hierarchical MySQL conversation operations."""

from app.db.mysql_client import MySQLClient


def list_conversations(client: MySQLClient) -> list[dict]:
    return client.fetch_all(
        """
        SELECT c.IDConv, c.Titulo, c.Estado,
               COUNT(cc.IDComentario) AS Comentarios
        FROM Conversacion c
        LEFT JOIN ComentarioConversacion cc ON cc.IDConv = c.IDConv
        GROUP BY c.IDConv, c.Titulo, c.Estado
        ORDER BY c.IDConv
        """
    )


def get_thread(client: MySQLClient, conversation_id: int) -> list[dict]:
    if conversation_id < 1:
        raise ValueError("El ID de conversación debe ser positivo.")
    return client.fetch_all(
        """
        WITH RECURSIVE arbol AS (
            SELECT cc.IDComentario, cc.IDComentarioPadre, cc.IDConv,
                   cc.IDU, u.Nombre, cc.Texto, cc.Fecha,
                   0 AS Nivel,
                   CAST(LPAD(cc.IDComentario, 10, '0') AS CHAR(1000)) AS Ruta
            FROM ComentarioConversacion cc
            JOIN Usuario u ON u.IDU = cc.IDU
            WHERE cc.IDConv = %s AND cc.IDComentarioPadre IS NULL
            UNION ALL
            SELECT cc.IDComentario, cc.IDComentarioPadre, cc.IDConv,
                   cc.IDU, u.Nombre, cc.Texto, cc.Fecha,
                   ar.Nivel + 1,
                   CONCAT(ar.Ruta, '.', LPAD(cc.IDComentario, 10, '0'))
            FROM ComentarioConversacion cc
            JOIN arbol ar ON cc.IDComentarioPadre = ar.IDComentario
            JOIN Usuario u ON u.IDU = cc.IDU
        )
        SELECT * FROM arbol ORDER BY Ruta
        """,
        (conversation_id,),
    )


def create_comment(
    client: MySQLClient,
    conversation_id: int,
    user_id: int,
    parent_id: int | None,
    text: str,
) -> dict:
    if not 1 <= conversation_id:
        raise ValueError("Conversación inválida.")
    if not 1 <= user_id:
        raise ValueError("Usuario inválido.")
    text = text.strip()
    if not 1 <= len(text) <= 400:
        raise ValueError("El comentario debe tener entre 1 y 400 caracteres.")

    with client.connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT Estado FROM Conversacion WHERE IDConv = %s",
                (conversation_id,),
            )
            conversation = cursor.fetchone()
            if not conversation:
                raise LookupError("La conversación no existe.")
            if conversation["Estado"] != "activa":
                raise PermissionError("Solo se permiten comentarios en conversaciones activas.")

            cursor.execute("SELECT IDU FROM Usuario WHERE IDU = %s", (user_id,))
            if not cursor.fetchone():
                raise LookupError("El usuario no existe.")

            if parent_id is not None:
                cursor.execute(
                    """
                    SELECT IDComentario FROM ComentarioConversacion
                    WHERE IDComentario = %s AND IDConv = %s
                    """,
                    (parent_id, conversation_id),
                )
                if not cursor.fetchone():
                    raise ValueError("El comentario padre no pertenece a la conversación.")

            cursor.execute(
                """
                INSERT INTO ComentarioConversacion
                    (IDConv, IDU, IDComentarioPadre, Texto)
                VALUES (%s, %s, %s, %s)
                """,
                (conversation_id, user_id, parent_id, text),
            )
            comment_id = cursor.lastrowid
            cursor.execute(
                "SELECT * FROM ComentarioConversacion WHERE IDComentario = %s",
                (comment_id,),
            )
            inserted = cursor.fetchone()
            connection.commit()
            return inserted
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
