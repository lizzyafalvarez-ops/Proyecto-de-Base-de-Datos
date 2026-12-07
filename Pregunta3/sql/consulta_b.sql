-- ============================================================
-- Ejercicio 3, inciso b
-- Publicaciones mejor recibidas por la comunidad
-- ============================================================
--
-- Identifica las publicaciones que presentan mayor cantidad de
-- reacciones positivas que negativas, incluyendo sus detalles y
-- la cantidad total de reacciones.
--
-- Definicion de reacciones (según la orientación):
--   Positivas: 'Me gusta', 'Me encanta', 'Me divierte'
--   Negativas: 'Me enoja', 'Me entristece'
--   Neutral:   'Me asombra' (no se usa en el análisis de positivas vs negativas)
--
-- Diseno:
--   - Se usa INNER JOIN entre Publicacion y Reaccionar porque solo
--     interesan publicaciones que tengan al menos una reacción
--     (una publicación sin reacciones no puede tener "más positivas
--     que negativas").
--   - Se agrupa por p.IDPub (clave primaria) para cumplir con
--     ONLY_FULL_GROUP_BY de MySQL. Todas las columnas seleccionadas
--     son funcionalmente dependientes de p.IDPub o u.IDU.
--   - Se cuenta positivas, negativas y total por separado con
--     SUM(CASE ...) y COUNT(*).
--   - El filtro HAVING compara positivas > negativas.
--   - Se ordena por total de reacciones descendente para mostrar
--     primero las más recibidas.
-- ============================================================

USE AquaLife;

SELECT
    p.IDPub,
    p.Texto,
    u.IDU AS IDAutor,
    u.Nombre AS NombreAutor,
    u.Email AS EmailAutor,
    SUM(CASE
            WHEN r.Tipo IN ('Me gusta', 'Me encanta', 'Me divierte') THEN 1
            ELSE 0
        END) AS TotalPositivas,
    SUM(CASE
            WHEN r.Tipo IN ('Me enoja', 'Me entristece') THEN 1
            ELSE 0
        END) AS TotalNegativas,
    COUNT(*) AS TotalReacciones
FROM Publicacion AS p
INNER JOIN Usuario AS u ON p.IDU = u.IDU
INNER JOIN Reaccionar AS r ON r.IDPub = p.IDPub
GROUP BY
    p.IDPub,
    p.Texto,
    u.IDU,
    u.Nombre,
    u.Email
HAVING TotalPositivas > TotalNegativas
ORDER BY TotalReacciones DESC, p.IDPub ASC;
