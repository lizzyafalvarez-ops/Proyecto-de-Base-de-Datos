"""Hierarchical MySQL conversation operations over the extended Comentar table."""

from db.mysql_client import MySQLClient


def list_conversations(client: MySQLClient) -> list[dict]:
    """Return all publications as conversation threads.

    Each row represents a publication that can host a conversation thread.
    IDPub is used as the conversation identifier.
    Publications without comments show 0 comments.
    """
    return client.fetch_all(
        """
        SELECT
            p.IDPub AS IDConv,
            p.Texto AS Titulo,
            'activa' AS Estado,
            COUNT(c.IDComentario) AS Comentarios
        FROM Publicacion p
        LEFT JOIN Comentar c ON c.IDPub = p.IDPub
            AND c.IDComentarioPadre IS NULL
        GROUP BY p.IDPub, p.Texto
        ORDER BY p.IDPub
        """
    )


def get_thread(client: MySQLClient, conversation_id: int) -> list[dict]:
    """Return the full comment thread for a publication (conversation_id = IDPub).

    Uses a recursive CTE to walk from root comments down to all replies.
    """
    if conversation_id < 1:
        raise ValueError("El ID de conversación debe ser positivo.")
    return client.fetch_all(
        """
        WITH RECURSIVE arbol AS (
            SELECT
                c.IDComentario,
                c.IDComentarioPadre,
                c.IDPub,
                c.IDU,
                u.Nombre,
                c.Comentario AS Texto,
                c.Fecha,
                0 AS Nivel,
                CAST(LPAD(c.IDComentario, 10, '0') AS CHAR(1000)) AS Ruta
            FROM Comentar c
            JOIN Usuario u ON u.IDU = c.IDU
            WHERE c.IDPub = %s AND c.IDComentarioPadre IS NULL
            UNION ALL
            SELECT
                c.IDComentario,
                c.IDComentarioPadre,
                c.IDPub,
                c.IDU,
                u.Nombre,
                c.Comentario AS Texto,
                c.Fecha,
                ar.Nivel + 1,
                CONCAT(ar.Ruta, '.', LPAD(c.IDComentario, 10, '0'))
            FROM Comentar c
            JOIN arbol ar ON c.IDComentarioPadre = ar.IDComentario
            JOIN Usuario u ON u.IDU = c.IDU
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
    """Insert a new comment (root or reply) into Comentar.

    conversation_id is interpreted as IDPub.
    """
    if not 1 <= conversation_id:
        raise ValueError("Publicación inválida.")
    if not 1 <= user_id:
        raise ValueError("Usuario inválido.")
    text = text.strip()
    if not 1 <= len(text) <= 400:
        raise ValueError("El comentario debe tener entre 1 y 400 caracteres.")

    with client.connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            # Validate publication exists
            cursor.execute(
                "SELECT IDPub FROM Publicacion WHERE IDPub = %s",
                (conversation_id,),
            )
            if not cursor.fetchone():
                raise LookupError("La publicación no existe.")

            # Validate user exists
            cursor.execute("SELECT IDU FROM Usuario WHERE IDU = %s", (user_id,))
            if not cursor.fetchone():
                raise LookupError("El usuario no existe.")

            # If parent_id given, validate it belongs to same publication
            if parent_id is not None:
                cursor.execute(
                    """
                    SELECT IDComentario FROM Comentar
                    WHERE IDComentario = %s AND IDPub = %s
                    """,
                    (parent_id, conversation_id),
                )
                if not cursor.fetchone():
                    raise ValueError("El comentario padre no pertenece a la publicación.")

            cursor.execute(
                """
                INSERT INTO Comentar
                    (IDU, IDPub, Comentario, IDComentarioPadre, Fecha)
                VALUES (%s, %s, %s, %s, CURDATE())
                """,
                (user_id, conversation_id, text, parent_id),
            )
            comment_id = cursor.lastrowid
            cursor.execute(
                "SELECT * FROM Comentar WHERE IDComentario = %s",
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
