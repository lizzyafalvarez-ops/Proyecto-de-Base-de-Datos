// ============================================================
-- Pregunta 4: Modelo Neo4j para conversaciones en hilos
-- ============================================================
--
-- Modelo equivalente al relacional, con los mismos identificadores
-- de comentarios para facilitar la comparación entre ambas bases.
--
-- Nodos:
--   - Usuario {IDU, Nombre, Email}
--   - Publicacion {IDPub, Texto}
--   - Comentario {IDComentario, Texto, Fecha}
--   - Conversacion {IDConv} (agrupación opcional por publicación)
--
-- Relaciones:
--   - (Publicacion)-[:TIENE_COMENTARIO]->(Comentario)
--   - (Comentario)-[:PUBLICADO_POR]->(Usuario)
--   - (Comentario)-[:RESPONDE_A]->(Comentario)  (jerarquía de hilos)
// ============================================================

// Restricciones de unicidad
CREATE CONSTRAINT usuario_id IF NOT EXISTS
FOR (u:Usuario) REQUIRE u.IDU IS UNIQUE;

CREATE CONSTRAINT publicacion_id IF NOT EXISTS
FOR (p:Publicacion) REQUIRE p.IDPub IS UNIQUE;

CREATE CONSTRAINT comentario_id IF NOT EXISTS
FOR (c:Comentario) REQUIRE c.IDComentario IS UNIQUE;

// ------------------------------------------------------------------
-- 1. Crear usuarios (mismos IDs que en MySQL)
// ------------------------------------------------------------------
UNWIND range(1, 10) AS id
MERGE (u:Usuario {IDU: id})
SET u.Nombre = CASE id
    WHEN 1 THEN 'Juan Perez'
    WHEN 2 THEN 'Maria Gomez'
    WHEN 3 THEN 'Carlos Lopez'
    WHEN 4 THEN 'Ana Ruiz'
    WHEN 5 THEN 'Luis Diaz'
    WHEN 6 THEN 'Sofia Torres'
    WHEN 7 THEN 'Diego Ramirez'
    WHEN 8 THEN 'Elena Vargas'
    WHEN 9 THEN 'Pedro Jimenez'
    WHEN 10 THEN 'Lucia Herrera'
END,
u.Email = CASE id
    WHEN 1 THEN 'juan@test.com'
    WHEN 2 THEN 'maria@test.com'
    WHEN 3 THEN 'carlos@test.com'
    WHEN 4 THEN 'ana@test.com'
    WHEN 5 THEN 'luis@test.com'
    WHEN 6 THEN 'sofia@test.com'
    WHEN 7 THEN 'diego@test.com'
    WHEN 8 THEN 'elena@test.com'
    WHEN 9 THEN 'pedro@test.com'
    WHEN 10 THEN 'lucia@test.com'
END;

// ------------------------------------------------------------------
-- 2. Crear publicaciones (mismos IDs que en MySQL)
// ------------------------------------------------------------------
UNWIND range(1, 20) AS id
MERGE (p:Publicacion {IDPub: id})
SET p.Texto = CASE id
    WHEN 1 THEN 'Caso diagnóstico: el pez no come. ¿Qué parámetros del acuario debemos revisar?'
    ELSE CONCAT('Caso diagnóstico colaborativo sobre el acuario de la publicación ', id, '.')
END;

// ------------------------------------------------------------------
-- 3. Crear comentarios raíz y subcomentarios encadenados
--    IDs: raíz = pub * 1000, respuesta n = pub * 1000 + n
-- ------------------------------------------------------------------
UNWIND range(1, 20) AS pub
// Comentario raíz de cada publicación
MERGE (raiz:Comentario {IDComentario: pub * 1000})
SET raiz.Texto = CASE pub
    WHEN 1 THEN 'Caso diagnóstico: el pez no come. ¿Qué parámetros del acuario debemos revisar?'
    ELSE CONCAT('Caso diagnóstico colaborativo sobre el acuario de la publicación ', pub, '.')
END,
raiz.Fecha = datetime('2026-01-01T00:00:00')

// Vincular raíz con publicación y usuario
MERGE (p:Publicacion {IDPub: pub})
MERGE (raiz)-[:PUBLICADO_POR]->(:Usuario {IDU: pub})
MERGE (p)-[:TIENE_COMENTARIO]->(raiz)

// Subcomentarios encadenados (20 por publicación)
UNWIND range(1, 20) AS n
MERGE (comentario:Comentario {IDComentario: pub * 1000 + n})
SET comentario.Texto = CONCAT('Subcomentario ', n, ': análisis, observación y solución colaborativa.'),
    comentario.Fecha = datetime('2026-01-01')

// Usuario que publica el subcomentario (rotar entre 1, 2, 3)
WITH comentario, pub, n
MERGE (u:Usuario {IDU: ((n - 1) % 3) + 1})
MERGE (comentario)-[:PUBLICADO_POR]->(u)

// Relacionar con la publicación
MERGE (p:Publicacion {IDPub: pub})
MERGE (p)-[:TIENE_COMENTARIO]->(comentario)

// Relación RESPONDE_A: cada respuesta apunta a su padre
WITH comentario, pub, n
WHERE n = 1
MERGE (padre:Comentario {IDComentario: pub * 1000})
MERGE (comentario)-[:RESPONDE_A]->(padre)

// Para n > 1, la respuesta apunta al comentario anterior
WITH comentario, pub, n
WHERE n > 1
MERGE (padreAnterior:Comentario {IDComentario: pub * 1000 + (n - 1)})
MERGE (comentario)-[:RESPONDE_A]->(padreAnterior);
