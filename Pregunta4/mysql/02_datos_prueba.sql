-- ============================================================
-- Pregunta 4: Datos de prueba para conversaciones en hilos
-- ============================================================
--
-- Crea 20 conversaciones (una por cada una de las primeras 20
-- publicaciones) con una cadena lineal de exactamente 20 subcomentarios
-- por conversación (hilo de diagnóstico colaborativo).
--
-- Los IDs coinciden con el modelo Neo4j para facilitar la comparación:
--   - Comentario raíz de la publicación N: IDComentario = N * 1000
--   - Subcomentario n de la conversación N: IDComentario = N * 1000 + n
-- ============================================================

USE AquaLife;

SET FOREIGN_KEY_CHECKS = 0;

-- Limpiar comentarios de prueba existentes (solo los de las primeras 20 publicaciones)
DELETE FROM Comentar WHERE IDPub BETWEEN 1 AND 20;

SET FOREIGN_KEY_CHECKS = 1;

-- ------------------------------------------------------------------
-- 1. Insertar comentarios raíz (inicio de cada hilo)
-- ------------------------------------------------------------------
-- Usamos IDs explícitos para coincidir con Neo4j: IDComentario = IDPub * 1000
INSERT INTO Comentar (IDComentario, IDU, IDPub, Comentario, IDComentarioPadre, Fecha)
SELECT
    p.IDPub * 1000 AS IDComentario,
    p.IDU AS IDU,
    p.IDPub AS IDPub,
    CASE p.IDPub
        WHEN 1 THEN 'Caso diagnóstico: el pez no come. ¿Qué parámetros del acuario debemos revisar?'
        ELSE CONCAT('Caso diagnóstico colaborativo sobre el acuario de la publicación ', p.IDPub, '.')
    END AS Comentario,
    NULL AS IDComentarioPadre,
    '2026-01-01' AS Fecha
FROM Publicacion p
WHERE p.IDPub BETWEEN 1 AND 20;

-- ------------------------------------------------------------------
-- 2. Insertar subcomentarios encadenados (20 por conversación)
-- ------------------------------------------------------------------
-- Cada subcomentario responde al anterior, formando una cadena lineal.
-- IDComentario = IDPub * 1000 + n  (donde n va de 1 a 20)
-- IDComentarioPadre = IDPub * 1000 + (n - 1), excepto n=1 que apunta a la raíz

DELIMITER //

DROP PROCEDURE IF EXISTS CrearHilosPrueba //

CREATE PROCEDURE CrearHilosPrueba()
BEGIN
    DECLARE v_pub INT DEFAULT 1;
    DECLARE v_n INT DEFAULT 1;
    DECLARE v_id_raiz INT;
    DECLARE v_id_padre INT;
    DECLARE v_id_comentario INT;
    DECLARE v_id_usuario INT;

    WHILE v_pub <= 20 DO
        -- ID del comentario raíz para esta publicación
        SET v_id_raiz = v_pub * 1000;
        SET v_id_padre = v_id_raiz;
        SET v_n = 1;

        WHILE v_n <= 20 DO
            -- ID del nuevo comentario
            SET v_id_comentario = v_pub * 1000 + v_n;

            -- Usuario que publica el subcomentario (rotar entre usuarios 1, 2, 3)
            SET v_id_usuario = ((v_n - 1) % 3) + 1;

            INSERT INTO Comentar (
                IDComentario, IDU, IDPub, Comentario, IDComentarioPadre, Fecha
            ) VALUES (
                v_id_comentario,
                v_id_usuario,
                v_pub,
                CONCAT('Subcomentario ', v_n, ': análisis, observación y solución colaborativa.'),
                v_id_padre,
                '2026-01-01'
            );

            -- El siguiente subcomentario responde a este
            SET v_id_padre = v_id_comentario;
            SET v_n = v_n + 1;
        END WHILE;

        SET v_pub = v_pub + 1;
    END WHILE;
END //

DELIMITER ;

-- Ejecutar el procedimiento para crear los hilos
CALL CrearHilosPrueba();

-- Eliminar el procedimiento temporal
DROP PROCEDURE IF EXISTS CrearHilosPrueba;

-- ------------------------------------------------------------------
-- 3. Verificación rápida
-- ------------------------------------------------------------------
SELECT
    'Comentarios raíz' AS tipo,
    COUNT(*) AS cantidad
FROM Comentar
WHERE IDComentarioPadre IS NULL
  AND IDPub BETWEEN 1 AND 20
UNION ALL
SELECT
    'Subcomentarios' AS tipo,
    COUNT(*) AS cantidad
FROM Comentar
WHERE IDComentarioPadre IS NOT NULL
  AND IDPub BETWEEN 1 AND 20
UNION ALL
SELECT
    'Hilos con 20+ respuestas' AS tipo,
    COUNT(*) AS cantidad
FROM (
    SELECT IDComentarioPadre
    FROM Comentar
    WHERE IDComentarioPadre IS NOT NULL
      AND IDPub BETWEEN 1 AND 20
    GROUP BY IDComentarioPadre
    HAVING COUNT(*) >= 20
) AS hilos_largos;
