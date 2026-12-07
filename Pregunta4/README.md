# Pregunta 4

Conversaciones en hilos de comentarios.

## Organización

- `sql/`: modificaciones y consultas sobre el modelo relacional.
- `neo4j/`: transformación de comentarios relacionales a un grafo Neo4j.

La representación SQL usa `IDComentario` e `IDComentarioPadre`. La representación Neo4j usa relaciones `RESPONDE_A` entre nodos `Comentario`.
