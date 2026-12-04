---
title: "Informe técnico: conversaciones jerárquicas y documentación de especies"
author: "AquaLife"
date: "1 de diciembre de 2026"
lang: es
fontsize: 11pt
geometry: margin=2.5cm
mainfont: "DejaVu Sans"
---

# 1. Comparación de diseños para conversaciones en comentarios

## 1.1 Contexto y criterio de comparación

AquaLife necesita representar conversaciones internas dentro de las publicaciones, de modo que un comentario pueda tener respuestas y estas, a su vez, pueden generar otros subcomentarios. Para evaluar las alternativas se comparó el diseño relacional implementado en MySQL con el modelo de grafo desarrollado en Neo4j.

Los datos de prueba contienen 20 conversaciones: una por cada una de las primeras 20 publicaciones. Cada hilo tiene una raíz y una cadena de exactamente 20 subcomentarios. Los identificadores fueron sincronizados: la raíz de la publicación $N$ tiene `IDComentario = N * 1000`, mientras que su subcomentario $n$ tiene `IDComentario = N * 1000 + n`.

## 1.2 Diseño relacional en MySQL

Se extendió la tabla existente `Comentar` en lugar de crear una tabla paralela. La solución agrega:

- `IDComentario INT NOT NULL AUTO_INCREMENT`, como clave primaria única.
- `IDComentarioPadre INT NULL`, como referencia autorrelacional al comentario padre.
- Índices sobre el padre, la publicación y el usuario.
- Triggers de inserción y actualización para impedir ciclos y comentarios que se asignen a sí mismos.

Los comentarios iniciales tienen `IDComentarioPadre = NULL`. Una respuesta apunta al identificador de su padre y todas las respuestas pertenecen a la publicación mediante `IDPub`.

Para recuperar el hilo completo, la consulta recursiva de MySQL ejecuta dos recorridos. Primero sube desde el comentario indicado hasta su raíz siguiendo `IDComentarioPadre`. Después baja desde la raíz y utiliza `WITH RECURSIVE` para obtener todos los descendientes. El sistema establece una profundidad máxima configurable de 10 000 iteraciones.

### Ventajas

- La tabla `Comentar` sigue siendo la fuente principal de los comentarios y conserva la integración con `Usuario` y `Publicacion`.
- La clave primaria propia permite que una persona escriba varios comentarios en una misma publicación, eliminando la limitación de la clave compuesta anterior.
- Las claves foráneas, índices y transacciones permiten aplicar integridad, consistencia y operaciones conocidas en SQL.
- El modelo combina comentarios simples y respuestas jerárquicas sin duplicar entidades ni fragmentar los datos.
- Es adecuado para reportes globales, conteos, filtros por usuario o publicación y análisis agregados.
- Los triggers detectan ciclos en inserciones y actualizaciones, protegiendo la estructura jerárquica.
- Las consultas 3g y 3h que utilizan `Comentar` pueden mantenerse sin cambios, pues usan las claves existentes `IDU` y `IDPub`.

### Desventajas

- La jerarquía se representa mediante una autorrelación y no mediante enlaces físicos entre registros.
- Recuperar todos los niveles requiere una consulta recursiva con mayor complejidad que una consulta SELECT ordinaria.
- Los recorridos profundos pueden llegar al límite de recursión y requerir ajuste de `cte_max_recursion_depth`.
- Las operaciones con varios niveles pueden ser costosas si no existen índices adecuados.
- La prevención de ciclos dentro de triggers puede aumentar la carga al insertar o actualizar datos.

## 1.3 Diseño con Neo4j

El modelo de grafo utiliza tres tipos principales de nodos:

- `Usuario`, con identificador, nombre y correo.
- `Publicacion`, con identificador y texto.
- `Comentario`, con identificador, texto y fecha.

Las relaciones representan directamente el dominio:

- `(Publicacion)-[:TIENE_COMENTARIO]->(Comentario)`.
- `(Comentario)-[:PUBLICADO_POR]->(Usuario)`.
- `(Comentario)-[:RESPONDE_A]->(Comentario)`.

Cada respuesta se une con su padre mediante `RESPONDE_A`. Por ejemplo, el primer subcomentario responde a la raíz y los subcomentarios siguientes responden al comentario anterior. En el conjunto de datos de prueba, se obtiene así una cadena lineal.

Para recuperar el hilo, el modelo primero identifica la raíz recorriendo `RESPONDE_A` hacia atrás desde el comentario inicial. Luego recorre rutas variables desde la raíz hacia sus descendientes.

### Ventajas

- La jerarquía se representa de forma natural mediante relaciones entre comentarios.
- Los recorridos por respuestas son expresivos y fáciles de visualizar.
- Agregar una respuesta significa crear un nodo y una relación con su padre.
- Es especialmente adecuado para hilos profundos, rutas y búsquedas centradas en relaciones.
- Las restricciones de unicidad se pueden aplicar directamente a los identificadores.
- La estructura permite ampliar el modelo con relaciones adicionales sin alterar tablas.

### Desventajas

- Introduce un segundo motor de datos y su administración, además de SQL.
- Las restricciones no reemplazan automáticamente todas las reglas transaccionales de dominio requeridas.
- Consultas globales, agregaciones y reportes generales pueden ser menos directas.
- Las búsquedas por propiedades dependen de índices y de un modelado cuidadoso.
- Si MySQL y Neo4j contienen los mismos comentarios, debe existir un mecanismo de sincronización.
- Mantener dos sistemas puede duplicar procesos de respaldos, migraciones y control de cambios.

## 1.4 Comparación aplicada al escenario

| Aspecto | MySQL relacional | Neo4j grafo |
|---|---|---|
| Representación | Autorrelación `IDComentarioPadre` | Relación `RESPONDE_A` |
| Obtención del hilo | `WITH RECURSIVE` ascendente y descendente | Recorridos Cypher por rutas variables |
| Integración | Usa el modelo operativo existente | Motor especializado adicional |
| Reportes globales | Adecuado | Posible, pero menos directo |
| Recorrido jerárquico | Complejo en profundidad | Expresivo y natural |
| Integridad | Claves foráneas, índices y triggers | Restricciones de unicidad y relaciones |
| Operación | Consolida la fuente dentro de AquaLife | Requiere sincronización si almacena datos duplicados |

## 1.5 Conclusión de la comparación

Para la operación principal de AquaLife, el diseño relacional ampliando `Comentar` resulta la opción más adecuada como fuente oficial. Está integrado con las entidades existentes, conserva claves foráneas y ofrece una mejor base para informes y análisis. Además, mantiene los comentarios simples y las respuestas en una única tabla.

Neo4j es más conveniente como vista especializada para explorar recorridos jerárquicos y visualizar conversaciones ramificadas. La implementación de Neo4j demuestra claramente el valor de los modelos de grafo, pero no resulta necesario como almacén único para el escenario descrito.

Se recomienda una solución híbrida si existen consultas de grafo frecuentes: MySQL conservaría los datos oficiales y Neo4j serviría como vista sincronizada para recorridos especializados. Esta arquitectura debe incluir un proceso de sincronización y manejo de conflictos, porque mantener ambos repositorios sin coordinación produciría información inconsistente.

# 2. Justificación del modelo MongoDB para documentación jerárquica de especies

## 2.1 Diseño seleccionado

La solución usa MongoDB porque permite representar cada especie como una unidad documental completa. Cada documento de la colección `especies` contiene:

- Un identificador `_id` alineado con `Especie.IDProd` de MySQL.
- Un `documento_principal` con los datos generales de la especie.
- Una matriz `documentos_secundarios` con documentos relacionados.

El `_id` conserva la trazabilidad con el sistema relacional. La consulta por identificador devuelve una sola ficha de especie junto con todos sus documentos secundarios.

El documento principal de la prueba incluye, entre otros campos, nombre común, nombre científico, categoría, sustrato, tipo de agua, temporada, cuidados, horas de luz y litros mínimos.

Los documentos secundarios embebidos son:

1. Certificado sanitario.
2. Guía de alimentación estacional.
3. Manual de tratamiento de enfermedades.
4. Historial de crecimiento.
5. Análisis de agua.

## 2.2 Por qué es conveniente embebérlos

Los documentos secundarios tienen una relación funcional fuerte con la especie: forman parte de su ficha y se consultan junto con ella. El modelo de referencia entre documentos obligaría a realizar varias lecturas o agregaciones para reconstruir la jerarquía.

El embebido proporciona las siguientes ventajas:

- Una única consulta por `_id` recupera la ficha principal y toda su información secundaria.
- Se evita el trabajo de reconstruir relaciones mediante claves entre colecciones.
- Los documentos secundarios pueden tener estructuras internas diferentes.
- MongoDB permite almacenar listas de objetos y campos opcionales sin una tabla auxiliar por cada tipo de documento.
- Los datos principales y secundarios se mantienen como una unidad semántica que representa una especie.
- La jerarquía se mantiene legible en el documento y puede mostrarse directamente en una aplicación.

## 2.3 Alternativa normalizada y sus limitaciones

Una alternativa sería guardar las fichas principales en una colección y los documentos secundarios en otra colección, vinculándolos mediante `_id` o `id_producto`. También se podría utilizar una colección general con `tipo_documento` y una referencia a la especie.

Esta alternativa sería útil si los documentos secundarios debieran compartirse entre muchas especies, actualizados como entidades independientes o consultados frecuentemente sin su ficha. Sin embargo, no coincide con el escenario presentado:

- Cada documento secundario pertenece a una especie concreta.
- La vista normal requiere agregar o unir documentos para reconstruir la ficha.
- Los tipos secundarios tienen campos heterogéneos, lo que encaja mejor en documentos embebidos.
- Se introduce más complejidad de consultas sin aportar reutilización real.

## 2.4 Consideraciones técnicas

El modelo crea tres índices:

- Índice único sobre `documento_principal.nombre_cientifico`.
- Índice sobre `documento_principal.categoria`.
- Índice sobre `documento_principal.nombre_comun`.

El índice único sobre el nombre científico impide registrar dos veces una especie con el mismo nombre científico. El índice de categoría facilita localizar especies por clasificación, mientras que el índice de nombre común mejora las búsquedas comerciales.

La consulta retorna los documentos secundarios ordenados por `tipo`. Si no existe el identificador solicitado, presenta `encontrado: false` y termina con un error controlado.

El embebido puede producir documentos mayores si en el futuro se agregan historiales extensos, grandes listas o archivos adjuntos. En ese caso debería separarse el contenido que crece de forma independiente. Para los cinco documentos de prueba y su finalidad actual, el modelo embebido es apropiado.

## 2.5 Justificación del modelo documental

MongoDB resulta más apropiado que una estructura completamente relacional para esta tarea porque el registro de una especie funciona como una ficha jerárquica con una sección principal y varias secciones secundarias. La base documental mantiene la estructura, permite campos variables y evita consultas distribuidas entre varias tablas.

La relación con MySQL se conserva mediante `_id` e `id_producto`, ambos correspondientes a `Especie.IDProd`. El modelo no reemplaza al sistema relacional: actúa como una vista documental orientada a las fichas completas de especies.

# 3. Conclusión general

Las tres tecnologías evaluadas tienen propósitos distintos:

- **MySQL** es apropiado para la administración integral de AquaLife, integridad referencial, operaciones transaccionales y reportes generales.
- **Neo4j** es apropiado para recorridos frecuentes de relaciones y representación visible de conversaciones ramificadas.
- **MongoDB** es apropiado para mantener fichas jerárquicas completas de especies y recuperar toda la documentación con una sola lectura.

Para el diseño final se recomienda conservar MySQL como fuente principal, utilizar Neo4j únicamente si los recorridos por conversaciones son una operación central frecuente y utilizar MongoDB para las fichas documentales de especies. Cuando se empleen varias bases, los identificadores comunes y los procesos de sincronización deben formar parte del diseño operativo para evitar divergencias.
