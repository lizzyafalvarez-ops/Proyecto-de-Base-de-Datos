-- ============================================================
-- Ejercicio 3, inciso c
-- Perfil demografico de la comunidad
-- ============================================================
--
-- Analiza la distribucion de edades de los usuarios de AquaLife
-- por rangos de diez anos (por ejemplo: 11 - 20, 21 - 30, ...),
-- devolviendo la cantidad de usuarios y el porcentaje por rango
-- de edad.
--
-- Diseno:
--   - Se usa una fecha de referencia fija (2026-01-01) en lugar de
--     CURDATE() para garantizar reproducibilidad, dado que los datos
--     del generador usan esa misma fecha como base para calcular
--     las fechas relativas.
--   - La edad se calcula con TIMESTAMPDIFF(YEAR, ...) entre la fecha
--     de nacimiento y la fecha de referencia.
--   - Los rangos se agrupan de 10 en 10 anos: 1-10, 11-20, 21-30, etc.
--   - Se devuelve la cantidad de usuarios y el porcentaje por rango.
--   - Los rangos se ordenan ascendente por el limite inferior del rango.
-- ============================================================

USE AquaLife;

-- Fecha de referencia para el calculo de edades (2026-01-01, misma que
-- usa el generador de datos como DEFAULT_REFERENCE_DATE).
SET @fecha_referencia = '2026-01-01';

WITH edades AS (
    SELECT
        IDU,
        TIMESTAMPDIFF(YEAR, FechaDeNacimiento, @fecha_referencia) AS Edad
    FROM Usuario
    WHERE FechaDeNacimiento <= @fecha_referencia
),
rangos AS (
    SELECT
        IDU,
        Edad,
        CONCAT(
            FLOOR((Edad - 1) / 10) * 10 + 1,
            '-',
            FLOOR((Edad - 1) / 10) * 10 + 10
        ) AS RangoEdad
    FROM edades
    WHERE Edad >= 1
),
conteos AS (
    SELECT RangoEdad, COUNT(*) AS Cantidad
    FROM rangos
    GROUP BY RangoEdad
),
total_usuarios AS (
    SELECT COUNT(*) AS Total FROM rangos
)
SELECT
    c.RangoEdad,
    c.Cantidad,
    ROUND(c.Cantidad * 100.0 / t.Total, 2) AS Porcentaje
FROM conteos AS c
CROSS JOIN total_usuarios AS t
ORDER BY CAST(SUBSTRING_INDEX(c.RangoEdad, '-', 1) AS UNSIGNED);
