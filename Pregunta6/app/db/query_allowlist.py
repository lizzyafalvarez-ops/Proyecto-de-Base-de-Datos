"""Validated, read-only allowlist for assignment SQL queries."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AllowlistQuery:
    key: str
    title: str
    sql: str


QUERIES = (
    AllowlistQuery(
        "Ej3_a_.sql",
        "Publicaciones con reacciones positivas",
        """
        SELECT p.`IDPub`, p.`Texto`, COUNT(*) AS Total_de_reacciones
        FROM `Publicacion` AS p
        JOIN `Reaccionar` AS r ON p.`IDPub` = r.`IDPub`
        GROUP BY p.`IDPub`, p.`Texto`
        HAVING SUM(CASE WHEN r.`Tipo` IN
               ('Me gusta', 'Me encanta', 'Me divierte') THEN 1 ELSE 0 END)
             > SUM(CASE WHEN r.`Tipo` IN
               ('Me enoja', 'Me entristece') THEN 1 ELSE 0 END)
        """,
    ),
    AllowlistQuery(
        "Eje_b_.sql",
        "Usuarios con más reacciones por publicación",
        """
        SELECT u.Nombre AS Persona_que_publica, p.`Texto`,
               COUNT(r.IDPub) AS total_de_reacciones
        FROM Publicacion AS p
        JOIN Usuario AS u ON p.IDU = u.IDU
        JOIN Reaccionar AS r ON r.IDPub = p.IDPub
        GROUP BY u.Nombre, u.IDU, p.IDPub, p.Texto
        ORDER BY total_de_reacciones DESC
        """,
    ),
    AllowlistQuery(
        "Eje_c_.sql",
        "Distribución de edades",
        """
        WITH edades AS (
          SELECT TIMESTAMPDIFF(YEAR, FechaDeNacimiento, CURDATE()) AS Edad
          FROM Usuario
        ), rangos AS (
          SELECT CONCAT(FLOOR((Edad - 1) / 10) * 10 + 1, '-',
                        FLOOR((Edad - 1) / 10) * 10 + 10) AS RangoEdad
          FROM edades WHERE Edad >= 1
        ), conteos AS (
          SELECT RangoEdad, COUNT(*) AS Cantidad
          FROM rangos GROUP BY RangoEdad
        ), total_usuarios AS (
          SELECT COUNT(*) AS Total FROM rangos
        )
        SELECT c.RangoEdad, c.Cantidad,
               ROUND(c.Cantidad * 100.0 / t.Total, 2) AS Porcentaje
        FROM conteos c CROSS JOIN total_usuarios t
        ORDER BY CAST(SUBSTRING_INDEX(c.RangoEdad, '-', 1) AS UNSIGNED)
        """,
    ),
    AllowlistQuery(
        "Eje_e_.sql",
        "Vendedores mejor calificados",
        """
        SELECT u.Nombre, u.Email, u.DireccionParticular,
               SUM(c.Cantidad) AS TotalProductosVendidos,
               ROUND(AVG(c.Puntuacion), 2) AS CalificacionPromedio
        FROM Compra AS c
        JOIN Usuario AS u ON u.IDU = c.IDUV
        WHERE c.Puntuacion IS NOT NULL
        GROUP BY u.IDU, u.Nombre, u.Email, u.DireccionParticular
        HAVING AVG(c.Puntuacion) IS NOT NULL
        ORDER BY CalificacionPromedio DESC LIMIT 5
        """,
    ),
    AllowlistQuery(
        "consulta_d.sql",
        "Especie más popular por tipo de agua",
        """
        WITH contrib AS (
          SELECT ta.IDTA, ta.Tipo AS tipo_agua, e.IDProd,
                 e.NombreComun, e.Categoria, COUNT(*) AS total_contribuciones
          FROM Contribucion c
          JOIN Especie e ON e.IDProd = c.IDProd
          JOIN TipoAgua ta ON ta.IDTA = e.IDTA
          GROUP BY ta.IDTA, ta.Tipo, e.IDProd, e.NombreComun, e.Categoria
        ), ranking_especies AS (
          SELECT tipo_agua, NombreComun AS especie_mas_popular,
                 Categoria AS categoria_de_la_especie,
                 total_contribuciones,
                 ROW_NUMBER() OVER (
                   PARTITION BY IDTA
                   ORDER BY total_contribuciones DESC, NombreComun ASC
                 ) AS posicion
          FROM contrib
        )
        SELECT tipo_agua, especie_mas_popular,
               categoria_de_la_especie, total_contribuciones
        FROM ranking_especies
        WHERE posicion = 1
        ORDER BY total_contribuciones DESC
        """,
    ),
)


def get_allowlisted_query(key: str) -> AllowlistQuery:
    for query in QUERIES:
        if query.key == key:
            return query
    raise ValueError("Consulta no permitida.")
