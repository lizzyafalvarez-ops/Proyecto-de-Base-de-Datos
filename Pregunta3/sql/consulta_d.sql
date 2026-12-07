-- ============================================================
-- Ejercicio 3, inciso d
-- Tendencias de contribucion segun el tipo de agua
-- ============================================================
--
-- Examina como varian las bitacoras de mantenimiento (contribuciones)
-- de acuerdo con el tipo de agua, identificando la especie y su
-- categoria mas popular en cada tipo de agua.
--
-- Diseno:
--   - Se agrupan las contribuciones por especie y tipo de agua.
--   - Se usa ROW_NUMBER() particionado por tipo de agua para rankear
--     las especies por cantidad de contribuciones dentro de cada grupo.
--   - Se selecciona solo la especie #1 (mas popular) de cada tipo de agua.
--   - Se incluye el total de contribuciones por tipo de agua como
--     contexto para entender la relevancia relativa de la especie
--     mas popular dentro de cada categoria.
--   - Se ordena por total de contribuciones del tipo de agua
--     descendente para mostrar primero los tipos de agua con mas
--     actividad de contribucion.
-- ============================================================

USE AquaLife;

WITH contrib AS (
    SELECT
        ta.IDTA,
        ta.Tipo AS tipo_agua,
        e.IDProd,
        e.NombreComun,
        e.Categoria,
        COUNT(*) AS total_contribuciones_especie
    FROM Contribucion c
    INNER JOIN Especie e ON e.IDProd = c.IDProd
    INNER JOIN TipoAgua ta ON ta.IDTA = e.IDTA
    GROUP BY ta.IDTA, ta.Tipo, e.IDProd, e.NombreComun, e.Categoria
),
ranking_especies AS (
    SELECT
        IDTA,
        tipo_agua,
        NombreComun AS especie_mas_popular,
        Categoria AS categoria_de_la_especie,
        total_contribuciones_especie,
        ROW_NUMBER() OVER (
            PARTITION BY IDTA
            ORDER BY total_contribuciones_especie DESC, NombreComun ASC
        ) AS posicion
    FROM contrib
),
totales_por_tipo_agua AS (
    SELECT
        IDTA,
        tipo_agua,
        SUM(total_contribuciones_especie) AS total_contribuciones_tipo_agua
    FROM contrib
    GROUP BY IDTA, tipo_agua
)
SELECT
    r.tipo_agua,
    t.total_contribuciones_tipo_agua,
    r.especie_mas_popular,
    r.categoria_de_la_especie,
    r.total_contribuciones_especie,
    ROUND(
        r.total_contribuciones_especie * 100.0 / t.total_contribuciones_tipo_agua,
        2
    ) AS porcentaje_sobre_tipo_agua
FROM ranking_especies r
INNER JOIN totales_por_tipo_agua t ON t.IDTA = r.IDTA
WHERE r.posicion = 1
ORDER BY t.total_contribuciones_tipo_agua DESC, r.tipo_agua ASC;
