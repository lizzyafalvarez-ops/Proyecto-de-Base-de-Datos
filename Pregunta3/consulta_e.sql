-- ============================================================
-- Ejercicio 3, inciso e
-- Vendedores mejor calificados
-- ============================================================
--
-- Muestra los cinco vendedores (tiendas y criadores) con mejor
-- calificacion promedio en la venta de especies y equipos,
-- ordenados de forma descendente.
--
-- De cada vendedor se incluye:
--   - Total de productos vendidos
--   - Calificacion promedio
--   - Nombre, correo electronico y direccion particular
--
-- Diseno:
--   - Se filtra solo compras con Puntuacion no nula, ya que solo esas
--     contribuyen a la calificacion promedio.
--   - Se agrupa por vendedor (IDUV) y sus datos personales.
--   - SUM(Cantidad) da el total de productos vendidos (unidades, no
--     numero de transacciones).
--   - AVG(Puntuacion) da la calificacion promedio.
--   - Se ordena por calificacion promedio descendente y se limita a 5.
--   - GROUP BY completo para cumplir con ONLY_FULL_GROUP_BY de MySQL.
-- ============================================================

USE AquaLife;

SELECT
    u.IDU AS IDVendedor,
    u.Nombre AS NombreVendedor,
    u.Email AS EmailVendedor,
    u.DireccionParticular AS DireccionVendedor,
    SUM(c.Cantidad) AS TotalProductosVendidos,
    ROUND(AVG(c.Puntuacion), 2) AS CalificacionPromedio
FROM Compra AS c
INNER JOIN Usuario AS u ON u.IDU = c.IDUV
WHERE c.Puntuacion IS NOT NULL
GROUP BY
    u.IDU,
    u.Nombre,
    u.Email,
    u.DireccionParticular
ORDER BY CalificacionPromedio DESC, u.IDU ASC
LIMIT 5;
