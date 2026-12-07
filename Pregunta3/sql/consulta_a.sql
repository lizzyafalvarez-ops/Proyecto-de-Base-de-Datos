-- ============================================================
-- Ejercicio 3, inciso a
-- Termometro de la comunidad
-- ============================================================
--
-- Calcula la cantidad total de reacciones recibidas por cada
-- publicacion, incluyendo la informacion de la publicacion y de su autor.
--
-- Diseno:
--   - Se usa LEFT JOIN entre Publicacion y Reaccionar para incluir
--     tambien publicaciones que no tienen reacciones (total = 0).
--   - Se agrupa por p.IDPub (clave primaria de Publicacion), que es la
--     forma correcta y segura de identificar cada publicacion de forma
--     unica. Todas las columnas seleccionadas son funcionalmente
--     dependientes de p.IDPub o de u.IDU, por lo que cumplen con
--     ONLY_FULL_GROUP_BY de MySQL.
--   - Se usa COUNT(r.IDPub) en lugar de COUNT(*) para que publicaciones
--     sin reacciones devuelvan 0 en lugar de 1.
--   - Se incluyen IDPub, Texto, Nombre y Email del autor, tal como pide
--     la orientacion ("informacion de la publicacion y de su autor").
--   - Se ordena de mayor a menor cantidad de reacciones.
-- ============================================================

USE AquaLife;

SELECT
    p.IDPub,
    p.Texto,
    u.IDU AS IDAutor,
    u.Nombre AS NombreAutor,
    u.Email AS EmailAutor,
    COUNT(r.IDPub) AS TotalReacciones
FROM Publicacion AS p
INNER JOIN Usuario AS u ON p.IDU = u.IDU
LEFT JOIN Reaccionar AS r ON r.IDPub = p.IDPub
GROUP BY
    p.IDPub,
    p.Texto,
    u.IDU,
    u.Nombre,
    u.Email
ORDER BY TotalReacciones DESC, p.IDPub ASC;
