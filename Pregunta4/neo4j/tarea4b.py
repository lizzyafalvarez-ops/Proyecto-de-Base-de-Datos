# Parte NoSQL de la Pregunta 4.
# Este modulo transforma la tabla relacional Comentar en un grafo Neo4j.
#
# Usuarios, comentarios y publicaciones son nodos. La relacion central
# RESPONDE_A une una respuesta con su comentario padre. De esta manera,
# el hilo se recupera recorriendo relaciones desde la raiz, sin joins
# recursivos ni consultas encadenadas desde la tabla relacional.

import os
from typing import Any, cast

import mysql.connector
from neo4j import READ_ACCESS, GraphDatabase

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "database": os.getenv("MYSQL_DATABASE", "AquaLife"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root"),
}

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

TABLA = "Comentar"
LOTE = 3000
_driver = None


def get_driver():
    """Crea una sola conexion reutilizable con Neo4j."""
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            NEO4J_URI,
            auth=(NEO4J_USER, NEO4J_PASSWORD),
        )
    return _driver


def obtener_raiz_mas_reciente(id_pub=59):
    """
    Busca el comentario principal mas reciente de una publicacion.

    Un comentario principal tiene IDComentarioPadre = NULL. Se usa como
    punto de partida para cargar y recuperar el hilo completo.
    """
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT IDComentario
        FROM Comentar
        WHERE IDPub = %s AND IDComentarioPadre IS NULL
        ORDER BY IDComentario DESC
        LIMIT 1
    """,
        (id_pub,),
    )
    fila = cur.fetchone()
    cur.close()
    conn.close()

    if fila is None:
        return None

    fila_dict = cast(dict[str, Any], fila)
    return fila_dict["IDComentario"]


def cargar(id_comentario=None):
    """
    Copia datos de MySQL a Neo4j.

    Si recibe el ID de una raiz, usa una consulta recursiva para obtener
    solamente ese hilo. Si no recibe un ID, consulta todos los comentarios.
    Los datos se organizan en tres nodos y tres relaciones:

    - (Usuario)-[:ESCRIBIO]->(Comentario)
    - (Comentario)-[:PERTENECE_A]->(Publicacion)
    - (Comentario)-[:RESPONDE_A]->(ComentarioPadre)
    """
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cur = conn.cursor(dictionary=True)

    if id_comentario is None:
        cur.execute(f"""
            SELECT IDComentario, IDComentarioPadre, IDU, IDPub, Comentario, Fecha
            FROM {TABLA}
            ORDER BY IDComentario
        """)
    else:
        cur.execute(
            """
            WITH RECURSIVE Hilo AS (
                SELECT c.IDComentario, c.IDComentarioPadre, c.IDU,
                       c.IDPub, c.Comentario, c.Fecha
                FROM Comentar AS c
                WHERE c.IDComentario = %s

                UNION ALL

                SELECT c.IDComentario, c.IDComentarioPadre, c.IDU,
                       c.IDPub, c.Comentario, c.Fecha
                FROM Comentar AS c
                INNER JOIN Hilo AS h
                    ON c.IDComentarioPadre = h.IDComentario
            )
            SELECT IDComentario, IDComentarioPadre, IDU, IDPub,
                   Comentario, Fecha
            FROM Hilo
            ORDER BY IDComentario
        """,
            (id_comentario,),
        )

    rows = cast(list[dict[str, Any]], cur.fetchall())
    cur.close()
    conn.close()

    total = len(rows)

    with get_driver().session() as session:
        # Unicidad: dos filas no pueden tener el mismo identificador dentro
        # de un tipo de nodo. Estas restricciones tambien aceleran las busquedas.
        session.run(
            "CREATE CONSTRAINT comentario_id IF NOT EXISTS FOR (c:Comentario) REQUIRE c.IDComentario IS UNIQUE"
        )
        session.run(
            "CREATE CONSTRAINT usuario_id IF NOT EXISTS FOR (u:Usuario) REQUIRE u.IDU IS UNIQUE"
        )
        session.run(
            "CREATE CONSTRAINT publicacion_id IF NOT EXISTS FOR (p:Publicacion) REQUIRE p.IDPub IS UNIQUE"
        )

        # Primera pasada: crea usuarios, publicaciones y comentarios,
        # ademas de las relaciones de autor y pertenencia.
        for i in range(0, total, LOTE):
            lote = rows[i : i + LOTE]
            session.run(
                """
                UNWIND $rows AS r
                MERGE (c:Comentario {IDComentario: r.IDComentario})
                SET c.Comentario = r.Comentario,
                    c.Fecha = r.Fecha
                MERGE (u:Usuario {IDU: r.IDU})
                MERGE (p:Publicacion {IDPub: r.IDPub})
                MERGE (u)-[:ESCRIBIO]->(c)
                MERGE (c)-[:PERTENECE_A]->(p)
            """,
                rows=lote,
            ).consume()

        # Segunda pasada: solo las respuestas tienen padre. En Neo4j,
        # IDComentarioPadre se convierte en la relacion RESPONDE_A.
        con_padre = [r for r in rows if r["IDComentarioPadre"] is not None]
        for i in range(0, len(con_padre), LOTE):
            lote = con_padre[i : i + LOTE]
            session.run(
                """
                UNWIND $rows AS r
                MATCH (c:Comentario {IDComentario: r.IDComentario})
                MATCH (padre:Comentario {IDComentario: r.IDComentarioPadre})
                MATCH (c)-[:PERTENECE_A]->(p:Publicacion)
                MATCH (padre)-[:PERTENECE_A]->(p)
                MERGE (c)-[:RESPONDE_A]->(padre)
            """,
                rows=lote,
            ).consume()

    return total


def obtener_hilo(id_comentario, session=None):
    """
    Devuelve la raiz y todos sus descendientes desde Neo4j.

    La consulta recorre hacia abajo la relacion RESPONDE_A. Cada vez que
    avanza un hijo, length(path) suma un nivel: la raiz tiene nivel cero,
    una respuesta directa tiene nivel uno y asi sucesivamente.
    """
    query = """
        MATCH (raiz:Comentario {IDComentario: $idComentario})
        MATCH path = (raiz)<-[:RESPONDE_A*0..]-(c:Comentario)
        OPTIONAL MATCH (c)-[:RESPONDE_A]->(padre:Comentario)
        MATCH (u:Usuario)-[:ESCRIBIO]->(c)
        RETURN c.IDComentario AS IDComentario,
               padre.IDComentario AS IDComentarioPadre,
               u.IDU AS IDU,
               c.Comentario AS Comentario,
               c.Fecha AS Fecha,
               length(path) AS Nivel
        ORDER BY Nivel, IDComentario
    """

    if session is not None:
        return [
            dict(record) for record in session.run(query, idComentario=id_comentario)
        ]

    with get_driver().session(default_access_mode=READ_ACCESS) as read_session:
        return [
            dict(record)
            for record in read_session.run(query, idComentario=id_comentario)
        ]
