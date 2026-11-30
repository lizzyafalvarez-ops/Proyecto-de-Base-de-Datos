# Pregunta 4: conversaciones internas en comentarios

Esta propuesta extiende la tabla existente `Comentar` para permitir conversaciones
en hilos (subcomentarios). Se agregan dos columnas:

- `IDComentario INT NOT NULL AUTO_INCREMENT` — identificador único de cada comentario (clave primaria).
- `IDComentarioPadre INT NULL` — referencia auto-referencial al comentario padre (`NULL` = inicio de hilo).

Se modificó el diseño de la base de datos relacional existente (`Comentar`) en lugar de crear tablas paralelas nuevas, cumpliendo con la orientación del proyecto.

## Archivos MySQL

1. `mysql/01_esquema.sql`: extiende la tabla `Comentar` con `IDComentario` y `IDComentarioPadre`, agrega índices y crea los triggers `trg_comentar_no_ciclo` (INSERT y UPDATE) para prevenir ciclos en la jerarquía de respuestas.
2. `mysql/02_datos_prueba.sql`: crea 20 conversaciones (una por cada una de las primeras 20 publicaciones), cada una con una cadena lineal de exactamente 20 subcomentarios.
3. `mysql/03_consulta_recursiva.sql`: dado `@IDComentarioInicial`, obtiene el árbol completo de la conversación desde la raíz hasta todos los descendientes.

## Ejecución

Desde la raíz del proyecto:

```bash
mysql -uroot -proot AquaLife < Pregunta4/mysql/01_esquema.sql
mysql -uroot -proot AquaLife < Pregunta4/mysql/02_datos_prueba.sql
mysql -uroot -proot AquaLife < Pregunta4/mysql/03_consulta_recursiva.sql
```

## Modelo

- `Comentar.IDComentario` es la clave primaria única de cada comentario.
- `Comentar.IDComentarioPadre` vincula una respuesta con su comentario padre (`NULL` = inicio de hilo).
- Un comentario padre nulo representa el inicio del hilo (raíz).
- Al tener `IDComentario` como PK propia, un mismo usuario puede escribir varios comentarios en la misma publicación.

`03_consulta_recursiva.sql` puede cambiar `@IDComentarioInicial` por cualquier comentario del hilo; la consulta sube hasta la raíz y luego baja por todos los descendientes. Las raíces usan el identificador `IDPub * 1000`.

## Identificadores coincidentes con Neo4j

Para facilitar la comparación entre ambas bases de datos, los IDs de comentarios siguen el esquema:

- Comentario raíz de publicación N: `IDComentario = N * 1000`
- Subcomentario n de la conversación N: `IDComentario = N * 1000 + n`

## Archivos Neo4j

1. `neo4j/01_modelo_y_datos.cypher`: crea restricciones, 20 publicaciones, 10 usuarios, comentarios raíz y subcomentarios encadenados (20 por publicación).
2. `neo4j/02_consulta_recursiva.cypher`: dado `IDComentarioInicial`, obtiene el hilo completo de su conversación.

## Ejecución en Neo4j

Desde la raíz del proyecto:

```bash
docker compose up -d neo4j
docker exec -i aqualife_neo4j cypher-shell -u neo4j -p password < Pregunta4/neo4j/01_modelo_y_datos.cypher
docker exec -i aqualife_neo4j cypher-shell -u neo4j -p password --format plain < Pregunta4/neo4j/02_consulta_recursiva.cypher
```

El modelo usa nodos `Usuario`, `Publicacion` y `Comentario`. La relación `RESPONDE_A` representa las respuestas, el usuario se conecta mediante `PUBLICADO_POR`, y la publicación mediante `TIENE_COMENTARIO`. El recorrido variable permite obtener todos los descendientes del comentario inicial.

## Comparación de los diseños

La [comparación relacional y de grafo](04_comparacion.md) explica las ventajas y desventajas de MySQL y Neo4j para resolver conversaciones internas mediante respuestas jerárquicas.

## Impacto en consultas existentes (Tarea 3)

Se verificó que las consultas 3g (`sp_analisis_usuario`) y 3h (análisis de influencers) que usan la tabla `Comentar` siguen funcionando sin cambios, ya que ninguna depende de la antigua clave compuesta `(IDU, IDPub)`; todas usan `IDU` o `IDPub` individualmente en JOINs o `COUNT(*)`.
