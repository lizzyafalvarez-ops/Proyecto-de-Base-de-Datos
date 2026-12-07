USE AquaLife;

SET @pub = 59;

-- Comentario raíz de la publicación seleccionada.
SET @raiz = (
    SELECT IDComentario
    FROM Comentar
    WHERE IDPub = @pub
      AND IDComentarioPadre IS NULL
    ORDER BY IDComentario DESC
    LIMIT 1
);

WITH RECURSIVE Conversacion AS (
    SELECT
        c.IDComentario,
        c.IDComentarioPadre,
        c.IDU,
        c.IDPub,
        c.Comentario,
        c.Fecha,
        0 AS Nivel
    FROM Comentar AS c
    WHERE c.IDComentario = @raiz
      AND c.IDPub = @pub

    UNION ALL

    SELECT
        c.IDComentario,
        c.IDComentarioPadre,
        c.IDU,
        c.IDPub,
        c.Comentario,
        c.Fecha,
        conv.Nivel + 1 AS Nivel
    FROM Comentar AS c
    INNER JOIN Conversacion AS conv
        ON c.IDComentarioPadre = conv.IDComentario
    WHERE c.IDPub = @pub
)
SELECT
    IDComentario,
    IDComentarioPadre,
    IDU,
    IDPub,
    Nivel,
    Comentario,
    Fecha
FROM Conversacion
ORDER BY Nivel, IDComentario;
