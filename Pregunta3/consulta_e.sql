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
--   - Primero se agrega por IDUV (vendedor) para reducir filas antes
--     del JOIN con Usuario, mejorando el rendimiento.
--   - SUM(Cantidad) da el total de productos vendidos (unidades, no
--     numero de transacciones).
--   - AVG(Puntuacion) da la calificacion promedio.
--   - Se ordena por calificacion promedio descendente y se limita a 5.
-- ============================================================

USE AquaLife;

SELECT
    c_agg.IDUV AS IDVendedor,
    u.Nombre AS NombreVendedor,
    u.Email AS EmailVendedor,
    u.DireccionParticular AS DireccionVendedor,
    c_agg.TotalProductosVendidos,
    c_agg.CalificacionPromedio
FROM (
    SELECT
        IDUV,
        SUM(Cantidad) AS TotalProductosVendidos,
        ROUND(AVG(Puntuacion), 2) AS CalificacionPromedio
    FROM Compra
    WHERE Puntuacion IS NOT NULL
    GROUP BY IDUV
) AS c_agg
INNER JOIN Usuario AS u ON u.IDU = c_agg.IDUV
ORDER BY c_agg.CalificacionPromedio DESC, c_agg.IDUV ASC
LIMIT 5;
