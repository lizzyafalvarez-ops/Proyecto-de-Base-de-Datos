-- ============================================================
-- Pregunta 4: Consulta recursiva para obtener conversación completa
-- ============================================================
--
-- Dado un comentario inicial (cualquier comentario de un hilo),
-- obtiene toda la conversación surgida a partir de la raíz de
-- ese hilo, incluyendo el comentario inicial y todas sus
-- respuestas en cualquier nivel de profundidad.
--
-- Uso: Cambie el valor de @IDComentarioInicial para consultar
-- otro hilo.
-- ============================================================

USE AquaLife;

SET SESSION cte_max_recursion_depth = 10000;

-- Comentario inicial desde el cual se parte (puede ser cualquier
-- comentario del hilo, no necesariamente la raíz).
SET @IDComentarioInicial = 1000;

WITH RECURSIVE
-- Paso 1: Subir hacia la raíz del hilo desde el comentario inicial.
-- Rastreamos el ID del comentario actual en cada nivel para saber
-- cuál es la raíz (el que tiene IDComentarioPadre IS NULL).
subir_hacia_raiz AS (
    SELECT
        c.IDComentario AS IDComentarioActual,
        c.IDComentarioPadre,
        c.IDPub,
        c.IDU,
        c.Comentario,
        c.Fecha,
        0 AS nivel
    FROM Comentar c
    WHERE c.IDComentario = @IDComentarioInicial

    UNION ALL

    SELECT
        p.IDComentario AS IDComentarioActual,
        p.IDComentarioPadre,
        p.IDPub,
        p.IDU,
        p.Comentario,
        p.Fecha,
        s.nivel + 1
    FROM Comentar p
    INNER JOIN subir_hacia_raiz s ON p.IDComentario = s.IDComentarioPadre
    WHERE s.IDComentarioPadre IS NOT NULL
),
-- Paso 2: Obtener la raíz real (el comentario con padre NULL).
raiz_real AS (
    SELECT IDComentarioActual AS IDComentarioRaiz
    FROM subir_hacia_raiz
    WHERE IDComentarioPadre IS NULL
    ORDER BY nivel DESC
    LIMIT 1
),
-- Paso 3: Bajar desde la raíz hacia todos los descendientes.
arbol_comentarios AS (
    -- Ancla: comentario raíz
    SELECT
        c.IDComentario,
        c.IDComentarioPadre,
        c.IDPub,
        c.IDU,
        u.Nombre AS NombreUsuario,
        c.Comentario,
        c.Fecha,
        0 AS Nivel,
        CAST(LPAD(c.IDComentario, 10, '0') AS CHAR(1000)) AS Ruta
    FROM Comentar c
    JOIN Usuario u ON u.IDU = c.IDU
    JOIN raiz_real rr ON c.IDComentario = rr.IDComentarioRaiz

    UNION ALL

    -- Respuestas: comentarios cuyo padre esté en el árbol
    SELECT
        c.IDComentario,
        c.IDComentarioPadre,
        c.IDPub,
        c.IDU,
        u.Nombre AS NombreUsuario,
        c.Comentario,
        c.Fecha,
        ac.Nivel + 1,
        CONCAT(ac.Ruta, '.', LPAD(c.IDComentario, 10, '0'))
    FROM Comentar c
    JOIN Usuario u ON u.IDU = c.IDU
    INNER JOIN arbol_comentarios ac ON c.IDComentarioPadre = ac.IDComentario
)
SELECT
    IDComentario,
    IDComentarioPadre,
    IDPub,
    IDU,
    NombreUsuario,
    Comentario,
    Fecha,
    Nivel,
    Ruta
FROM arbol_comentarios
ORDER BY Ruta;
