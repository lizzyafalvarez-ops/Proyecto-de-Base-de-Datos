-- ============================================================
-- Ejercicio 3, inciso h
-- Análisis de influencers y su impacto en ventas
-- ============================================================
--
-- Identifica a los 5 usuarios "influencers" de la comunidad y determina
-- si existe correlación entre su actividad y las ventas de las especies
-- con las que interactúan.
--
-- Para cada influencer calcula:
--   1) Puntaje de interacciones ponderado (Me gusta=1, Me encanta=2,
--      Me asombra=1.5, comentarios=2);
--   2) Las especies con las que más ha interactuado (publicaciones,
--      contribuciones, compras);
--   3) El incremento porcentual en ventas de esas especies en las 2
--      semanas posteriores a sus publicaciones/contribuciones versus las
--      2 semanas anteriores;
--   4) La tasa de conversión: porcentaje de usuarios que compraron
--      especies después de reaccionar a sus publicaciones.
--
-- NOTA: La tabla Publicacion no tiene un campo IDProd ni una relación
-- directa con Especie. Por eso las publicaciones se relacionan con
-- especies mediante menciones en su texto (LIKE sobre NombreComun o
-- NombreCientifico). Las contribuciones y compras sí tienen la relación
-- directa IDProd -> Especie.
--
-- CORRECCIONES respecto al archivo original:
--   - Los valores de Reaccionar.Tipo se usan con mayúscula inicial
--     ('Me gusta', 'Me encanta', 'Me asombra', ...) tal como están
--     definidos en el pool de datos generador.
--   - Se eliminaron los ~25 bloques de depuración con IDs hardcodeados
--     (1316, 1552, 345, 363, 205) que sobraban al final del archivo.
--
-- CORRECCIONES de diciembre 2026 (H.2, H.3 y H.4):
--   - Las tres partes eligen las "3 especies principales" de la misma
--     forma: mayor puntaje primero y, si hay empate, menor IDProd.
--     Antes H.3 y H.4 no desempataban, y MySQL elegia al azar entre
--     los empatados (el resultado podia cambiar de una ejecucion a otra).
--   - H.3 y H.4 cuentan solo compras de especies (JOIN con Especie),
--     igual que H.2. Antes podian elegir productos de equipo (filtros,
--     alimento...) como "especie principal".
-- ============================================================

USE AquaLife;

-- ============================================================
-- H.1: Los 5 influencers y su puntaje ponderado
-- ============================================================
WITH
    puntaje_reacciones AS (
        SELECT p.IDU, SUM(
                CASE r.Tipo
                    WHEN 'Me gusta' THEN 1
                    WHEN 'Me encanta' THEN 2
                    WHEN 'Me asombra' THEN 1.5
                    ELSE 0
                END
            ) AS puntos_reacciones
        FROM Publicacion p
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    puntaje_comentarios AS (
        SELECT p.IDU, COUNT(*) AS total_comentarios
        FROM Publicacion p
            INNER JOIN Comentar c ON c.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    ranking_influencers AS (
        SELECT
            u.IDU,
            u.Nombre,
            u.Email,
            COALESCE(pr.puntos_reacciones, 0) + 2 * COALESCE(pc.total_comentarios, 0) AS puntaje_interacciones
        FROM
            Usuario u
            INNER JOIN Publicacion pub ON pub.IDU = u.IDU
            LEFT JOIN puntaje_reacciones pr ON pr.IDU = u.IDU
            LEFT JOIN puntaje_comentarios pc ON pc.IDU = u.IDU
        GROUP BY
            u.IDU,
            u.Nombre,
            u.Email,
            pr.puntos_reacciones,
            pc.total_comentarios
    )
SELECT
    IDU AS Influencer,
    Nombre,
    Email,
    puntaje_interacciones AS PuntajeInteracciones
FROM ranking_influencers
ORDER BY puntaje_interacciones DESC, IDU ASC
LIMIT 5;

-- ============================================================
-- H.2: Especies más relacionadas con cada influencer
-- ============================================================
WITH
    puntaje_reacciones AS (
        SELECT p.IDU, SUM(
                CASE r.Tipo
                    WHEN 'Me gusta' THEN 1
                    WHEN 'Me encanta' THEN 2
                    WHEN 'Me asombra' THEN 1.5
                    ELSE 0
                END
            ) AS puntos_reacciones
        FROM Publicacion p
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    puntaje_comentarios AS (
        SELECT p.IDU, COUNT(*) AS total_comentarios
        FROM Publicacion p
            INNER JOIN Comentar c ON c.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    top_influencers AS (
        SELECT
            u.IDU,
            u.Nombre,
            COALESCE(pr.puntos_reacciones, 0) + 2 * COALESCE(pc.total_comentarios, 0) AS puntaje_interacciones
        FROM
            Usuario u
            INNER JOIN Publicacion pub ON pub.IDU = u.IDU
            LEFT JOIN puntaje_reacciones pr ON pr.IDU = u.IDU
            LEFT JOIN puntaje_comentarios pc ON pc.IDU = u.IDU
        GROUP BY
            u.IDU,
            u.Nombre,
            pr.puntos_reacciones,
            pc.total_comentarios
        ORDER BY puntaje_interacciones DESC, u.IDU ASC
        LIMIT 5
    ),
    publicaciones_especie AS (
        SELECT p.IDU, e.IDProd, COUNT(*) AS interacciones
        FROM Publicacion p
            INNER JOIN Especie e ON LOWER(p.Texto) LIKE CONCAT(
                '%', LOWER(TRIM(e.NombreComun)), '%'
            )
            OR LOWER(p.Texto) LIKE CONCAT(
                '%', LOWER(TRIM(e.NombreCientifico)), '%'
            )
        GROUP BY
            p.IDU,
            e.IDProd
    ),
    contribuciones_especie AS (
        SELECT c.IDU, c.IDProd, COUNT(*) AS interacciones
        FROM Contribucion c
        GROUP BY
            c.IDU,
            c.IDProd
    ),
    compras_especie AS (
        SELECT c.IDUC AS IDU, c.IDProd, SUM(c.Cantidad) AS interacciones
        FROM Compra c
            INNER JOIN Especie e ON e.IDProd = c.IDProd
        GROUP BY
            c.IDUC,
            c.IDProd
    ),
    likes_especie AS (
        SELECT g.IDU, g.IDProd, COUNT(*) AS interacciones
        FROM Gustar g
            INNER JOIN Especie e ON e.IDProd = g.IDProd
        GROUP BY
            g.IDU,
            g.IDProd
    ),
    interacciones_especie AS (
        SELECT IDU, IDProd, interacciones
        FROM publicaciones_especie
        UNION ALL
        SELECT IDU, IDProd, interacciones
        FROM contribuciones_especie
        UNION ALL
        SELECT IDU, IDProd, interacciones
        FROM compras_especie
        UNION ALL
        SELECT IDU, IDProd, interacciones
        FROM likes_especie
    ),
    puntaje_especie AS (
        SELECT ti.IDU, ti.Nombre, ti.puntaje_interacciones, e.IDProd, e.NombreComun, e.Categoria, SUM(COALESCE(ie.interacciones, 0)) AS puntaje_especies
        FROM
            top_influencers ti
            INNER JOIN interacciones_especie ie ON ie.IDU = ti.IDU
            INNER JOIN Especie e ON e.IDProd = ie.IDProd
        GROUP BY
            ti.IDU,
            ti.Nombre,
            ti.puntaje_interacciones,
            e.IDProd,
            e.NombreComun,
            e.Categoria
    ),
    especies_ordenadas AS (
        SELECT ps.*, ROW_NUMBER() OVER (
                PARTITION BY
                    ps.IDU
                ORDER BY ps.puntaje_especies DESC, ps.IDProd ASC
            ) AS posicion_especie
        FROM puntaje_especie ps
    )
SELECT
    IDU AS Influencer,
    Nombre AS NombreInfluencer,
    puntaje_interacciones AS PuntajeInteracciones,
    NombreComun AS Especie,
    Categoria,
    puntaje_especies AS InteraccionesEspecie
FROM especies_ordenadas
WHERE
    posicion_especie <= 3
ORDER BY
    puntaje_interacciones DESC,
    Influencer ASC,
    InteraccionesEspecie DESC,
    Especie ASC;

-- ============================================================
-- H.3: Incremento de ventas alrededor de publicaciones y
-- contribuciones de los influencers
-- ============================================================
WITH
    puntaje_reacciones AS (
        SELECT p.IDU, SUM(
                CASE r.Tipo
                    WHEN 'Me gusta' THEN 1
                    WHEN 'Me encanta' THEN 2
                    WHEN 'Me asombra' THEN 1.5
                    ELSE 0
                END
            ) AS puntos_reacciones
        FROM Publicacion p
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    puntaje_comentarios AS (
        SELECT p.IDU, COUNT(*) AS total_comentarios
        FROM Publicacion p
            INNER JOIN Comentar c ON c.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    top_influencers AS (
        SELECT u.IDU, u.Nombre, COALESCE(pr.puntos_reacciones, 0) + 2 * COALESCE(pc.total_comentarios, 0) AS puntaje
        FROM
            Usuario u
            INNER JOIN Publicacion pub ON pub.IDU = u.IDU
            LEFT JOIN puntaje_reacciones pr ON pr.IDU = u.IDU
            LEFT JOIN puntaje_comentarios pc ON pc.IDU = u.IDU
        GROUP BY
            u.IDU,
            u.Nombre,
            pr.puntos_reacciones,
            pc.total_comentarios
        ORDER BY puntaje DESC, u.IDU ASC
        LIMIT 5
    ),
    interacciones_especie AS (
        SELECT p.IDU, e.IDProd, COUNT(*) AS cantidad
        FROM Publicacion p
            INNER JOIN Especie e ON LOWER(p.Texto) LIKE CONCAT(
                '%', LOWER(TRIM(e.NombreComun)), '%'
            )
            OR LOWER(p.Texto) LIKE CONCAT(
                '%', LOWER(TRIM(e.NombreCientifico)), '%'
            )
        GROUP BY
            p.IDU,
            e.IDProd
        UNION ALL
        SELECT c.IDU, c.IDProd, COUNT(*) AS cantidad
        FROM Contribucion c
        GROUP BY
            c.IDU,
            c.IDProd
        UNION ALL
        SELECT c.IDUC, c.IDProd, SUM(c.Cantidad) AS cantidad
        FROM Compra c
            INNER JOIN Especie e ON e.IDProd = c.IDProd
        GROUP BY
            c.IDUC,
            c.IDProd
        UNION ALL
        SELECT g.IDU, g.IDProd, COUNT(*) AS cantidad
        FROM Gustar g
        GROUP BY
            g.IDU,
            g.IDProd
    ),
    especies_puntuadas AS (
        SELECT
            ie.IDU,
            ie.IDProd,
            SUM(ie.cantidad) AS puntaje_especie,
            ROW_NUMBER() OVER (
                PARTITION BY
                    ie.IDU
                ORDER BY SUM(ie.cantidad) DESC, ie.IDProd ASC
            ) AS posicion
        FROM interacciones_especie ie
        GROUP BY
            ie.IDU,
            ie.IDProd
    ),
    top_especies AS (
        SELECT IDU, IDProd
        FROM especies_puntuadas
        WHERE
            posicion <= 3
    ),
    eventos_publicacion AS (
        SELECT DISTINCT
            p.IDU,
            e.IDProd,
            p.Fecha AS FechaEvento
        FROM
            Publicacion p
            INNER JOIN Especie e ON LOWER(p.Texto) LIKE CONCAT(
                '%',
                LOWER(TRIM(e.NombreComun)),
                '%'
            )
            OR LOWER(p.Texto) LIKE CONCAT(
                '%',
                LOWER(TRIM(e.NombreCientifico)),
                '%'
            )
            INNER JOIN top_especies te ON te.IDU = p.IDU
            AND te.IDProd = e.IDProd
    ),
    eventos_contribucion AS (
        SELECT c.IDU, c.IDProd, c.Fecha AS FechaEvento
        FROM
            Contribucion c
            INNER JOIN top_especies te ON te.IDU = c.IDU
            AND te.IDProd = c.IDProd
    ),
    eventos AS (
        SELECT *
        FROM eventos_publicacion
        UNION
        SELECT *
        FROM eventos_contribucion
    ),
    ventas_antes AS (
        SELECT ev.IDU, ev.IDProd, SUM(co.Cantidad) AS cantidad_antes
        FROM eventos ev
            INNER JOIN Compra co ON co.IDProd = ev.IDProd
            AND co.Fecha >= DATE_SUB(
                ev.FechaEvento, INTERVAL 14 DAY
            )
            AND co.Fecha < ev.FechaEvento
        GROUP BY
            ev.IDU,
            ev.IDProd
    ),
    ventas_despues AS (
        SELECT ev.IDU, ev.IDProd, SUM(co.Cantidad) AS cantidad_despues
        FROM eventos ev
            INNER JOIN Compra co ON co.IDProd = ev.IDProd
            AND co.Fecha >= ev.FechaEvento
            AND co.Fecha <= DATE_ADD(
                ev.FechaEvento, INTERVAL 14 DAY
            )
        GROUP BY
            ev.IDU,
            ev.IDProd
    )
SELECT
    ti.IDU AS Influencer,
    ti.Nombre AS NombreInfluencer,
    e.NombreComun AS Especie,
    COALESCE(va.cantidad_antes, 0) AS Ventas14DiasAntes,
    COALESCE(vd.cantidad_despues, 0) AS Ventas14DiasDespues,
    CASE
        WHEN COALESCE(va.cantidad_antes, 0) = 0 THEN NULL
        ELSE ROUND(
            (
                COALESCE(vd.cantidad_despues, 0) - COALESCE(va.cantidad_antes, 0)
            ) * 100.0 / va.cantidad_antes,
            2
        )
    END AS IncrementoPorcentual
FROM
    top_influencers ti
    INNER JOIN eventos ev ON ev.IDU = ti.IDU
    INNER JOIN Especie e ON e.IDProd = ev.IDProd
    LEFT JOIN ventas_antes va ON va.IDU = ev.IDU
    AND va.IDProd = ev.IDProd
    LEFT JOIN ventas_despues vd ON vd.IDU = ev.IDU
    AND vd.IDProd = ev.IDProd
GROUP BY
    ti.IDU,
    ti.Nombre,
    e.IDProd,
    e.NombreComun,
    va.cantidad_antes,
    vd.cantidad_despues
ORDER BY ti.puntaje DESC, ti.IDU ASC, IncrementoPorcentual DESC;

-- ============================================================
-- H.4: Tasa de conversión de usuarios que reaccionan a publicaciones
-- de los influencers y compran una especie relacionada
-- ============================================================
WITH
    puntaje_reacciones AS (
        SELECT p.IDU, SUM(
                CASE r.Tipo
                    WHEN 'Me gusta' THEN 1
                    WHEN 'Me encanta' THEN 2
                    WHEN 'Me asombra' THEN 1.5
                    ELSE 0
                END
            ) AS puntos_reacciones
        FROM Publicacion p
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    puntaje_comentarios AS (
        SELECT p.IDU, COUNT(*) AS total_comentarios
        FROM Publicacion p
            INNER JOIN Comentar c ON c.IDPub = p.IDPub
        GROUP BY
            p.IDU
    ),
    top_influencers AS (
        SELECT u.IDU, u.Nombre, COALESCE(pr.puntos_reacciones, 0) + 2 * COALESCE(pc.total_comentarios, 0) AS puntaje
        FROM
            Usuario u
            INNER JOIN Publicacion pub ON pub.IDU = u.IDU
            LEFT JOIN puntaje_reacciones pr ON pr.IDU = u.IDU
            LEFT JOIN puntaje_comentarios pc ON pc.IDU = u.IDU
        GROUP BY
            u.IDU,
            u.Nombre,
            pr.puntos_reacciones,
            pc.total_comentarios
        ORDER BY puntaje DESC, u.IDU ASC
        LIMIT 5
    ),
    interacciones_especie AS (
        SELECT p.IDU, e.IDProd, COUNT(*) AS cantidad
        FROM
            top_influencers ti
            INNER JOIN Publicacion p ON p.IDU = ti.IDU
            INNER JOIN Especie e ON LOWER(p.Texto) LIKE CONCAT(
                '%',
                LOWER(TRIM(e.NombreComun)),
                '%'
            )
            OR LOWER(p.Texto) LIKE CONCAT(
                '%',
                LOWER(TRIM(e.NombreCientifico)),
                '%'
            )
        GROUP BY
            p.IDU,
            e.IDProd
        UNION ALL
        SELECT c.IDU, c.IDProd, COUNT(*) AS cantidad
        FROM
            top_influencers ti
            INNER JOIN Contribucion c ON c.IDU = ti.IDU
        GROUP BY
            c.IDU,
            c.IDProd
        UNION ALL
        SELECT c.IDUC, c.IDProd, SUM(c.Cantidad) AS cantidad
        FROM top_influencers ti
            INNER JOIN Compra c ON c.IDUC = ti.IDU
            INNER JOIN Especie e ON e.IDProd = c.IDProd
        GROUP BY
            c.IDUC,
            c.IDProd
        UNION ALL
        SELECT g.IDU, g.IDProd, COUNT(*) AS cantidad
        FROM top_influencers ti
            INNER JOIN Gustar g ON g.IDU = ti.IDU
        GROUP BY
            g.IDU,
            g.IDProd
    ),
    especies_puntuadas AS (
        SELECT
            ie.IDU,
            ie.IDProd,
            SUM(ie.cantidad) AS puntaje_especie,
            ROW_NUMBER() OVER (
                PARTITION BY
                    ie.IDU
                ORDER BY SUM(ie.cantidad) DESC, ie.IDProd ASC
            ) AS posicion
        FROM interacciones_especie ie
        GROUP BY
            ie.IDU,
            ie.IDProd
    ),
    top_especies AS (
        SELECT IDU, IDProd
        FROM especies_puntuadas
        WHERE
            posicion <= 3
    ),
    usuarios_reactores AS (
        SELECT DISTINCT
            p.IDU AS Influencer,
            r.IDU AS UsuarioReactor
        FROM
            top_influencers ti
            INNER JOIN Publicacion p ON p.IDU = ti.IDU
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
    ),
    usuarios_convertidos AS (
        SELECT DISTINCT
            ur.Influencer,
            ur.UsuarioReactor
        FROM
            usuarios_reactores ur
            INNER JOIN Publicacion p ON p.IDU = ur.Influencer
            INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
            AND r.IDU = ur.UsuarioReactor
            INNER JOIN Compra co ON co.IDUC = ur.UsuarioReactor
            INNER JOIN top_especies te ON te.IDU = ur.Influencer
            AND te.IDProd = co.IDProd
        WHERE
            co.Fecha >= r.Fecha
            AND co.Fecha <= DATE_ADD(r.Fecha, INTERVAL 14 DAY)
    )
SELECT
    ti.IDU AS Influencer,
    ti.Nombre AS NombreInfluencer,
    COUNT(DISTINCT ur.UsuarioReactor) AS UsuariosQueReaccionaron,
    COUNT(DISTINCT uc.UsuarioReactor) AS UsuariosConvertidos,
    ROUND(
        CASE
            WHEN COUNT(DISTINCT ur.UsuarioReactor) = 0 THEN 0
            ELSE COUNT(DISTINCT uc.UsuarioReactor) * 100.0 / COUNT(DISTINCT ur.UsuarioReactor)
        END,
        2
    ) AS TasaConversionPorcentual
FROM
    top_influencers ti
    LEFT JOIN usuarios_reactores ur ON ur.Influencer = ti.IDU
    LEFT JOIN usuarios_convertidos uc ON uc.Influencer = ti.IDU
    AND uc.UsuarioReactor = ur.UsuarioReactor
GROUP BY
    ti.IDU,
    ti.Nombre,
    ti.puntaje
ORDER BY ti.puntaje DESC, ti.IDU ASC;