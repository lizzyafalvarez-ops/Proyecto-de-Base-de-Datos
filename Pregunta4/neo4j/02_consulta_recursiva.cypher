// ============================================================
-- Pregunta 4: Consulta recursiva en Neo4j para obtener hilo completo
-- ============================================================
--
-- Dado un comentario inicial (cualquier comentario de un hilo),
-- obtiene toda la conversación desde la raíz hasta todos los
-- descendientes.
--
-- Uso: Cambie el valor de IDComentarioInicial para consultar
-- otro hilo.
// ============================================================

WITH 1000 AS IDComentarioInicial

-- Paso 1: Encontrar la raíz del hilo subiendo por RESPONDE_A inversa
MATCH (inicial:Comentario {IDComentario: IDComentarioInicial})
MATCH (inicial)<-[:RESPONDE_A*0..]-(raiz:Comentario)
WHERE NOT (raiz)<-[:RESPONDE_A]-()

-- Paso 2: Obtener toda la conversación desde la raíz hacia abajo
MATCH ruta = (raiz)-[:RESPONDE_A*0..]-(desc:Comentario)
MATCH (desc)-[:PUBLICADO_POR]->(u:Usuario)
RETURN
    raiz.IDComentario AS IDComentarioRaiz,
    desc.IDComentario AS IDComentario,
    desc.IDComentarioPadre AS IDComentarioPadre,
    desc.IDPub AS IDPub,
    u.IDU AS IDU,
    u.Nombre AS NombreUsuario,
    desc.Texto AS Texto,
    desc.Fecha AS Fecha,
    length(ruta) AS Nivel
ORDER BY Nivel, desc.IDComentario;
