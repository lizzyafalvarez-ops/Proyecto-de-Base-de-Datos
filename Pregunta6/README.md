# Pregunta 6

Esta carpeta contiene la aplicación que permite usar y demostrar las consultas de
las preguntas anteriores desde una interfaz local.

## Cómo está organizada

- `app/app.py`: interfaz Streamlit y conexiones con los servicios.
- `app/config.py`: lee `MYSQL_URL` y `MONGODB_URL`; tiene valores locales por defecto.
- `app/db/mysql_client.py`: abre conexiones MySQL y ejecuta consultas o procedimientos.
- `app/db/mongo_client.py`: busca documentos en la colección `AquaLifeDocs.especies`.
- `app/db/query_allowlist.py`: lista las consultas SQL aprobadas que puede ejecutar la interfaz.
- `app/services/`: separa las operaciones por dominio: perfil, conversaciones, productos y especies.
- `app/tests/`: pruebas de validación, allowlist y operaciones de escritura.
- `Pregunta6.sql`: crea manualmente el procedimiento y el mecanismo de auditoría.

## Qué hace cada componente

**MySQL** representa los datos transaccionales y relacionales: usuarios, productos,
compras, publicaciones y reacciones. Streamlit no escribe SQL libre; las consultas
se toman de una allowlist para impedir modificaciones accidentales.

**MongoDB** representa las fichas completas de especies como documentos. Cada
documento tiene un `documento_principal` y varios `documentos_secundarios`; eso
permite almacenar información relacionada sin repartirla en muchas tablas.

**Procedimiento almacenado**: `sp_analisis_usuario` reúne compras, ventas, reacciones,
contribuciones y comentarios de un usuario dentro de un rango de fechas. La aplicación
primero obtiene el perfil y después llama al procedimiento con `callproc()`.

**Trigger de auditoría**: `Pregunta6_producto_precio_au` se ejecuta automáticamente
después de cambiar el precio de un producto. Guarda el precio anterior y el nuevo,
la fecha y el usuario de base de datos en `Pregunta6_AuditoriaProducto`.

## Consultas que no se pueden representar directamente

No todas las consultas pueden ser botones independientes sin perder su semántica:

- `consulta_i.sql` usa `_resumen_ventas`, una tabla o objeto agregado que no existe
en el esquema ni en el generador actual. Por eso aparece como explicación y no se
incorpora a la allowlist.
- Las consultas de la Pregunta 3 se representan como opciones aprobadas y retornan
filas/tablas; no ejecutan archivos `.sql` dinámicamente.
- La jerarquía de comentarios es recursiva: se representa con `WITH RECURSIVE` y
el campo `Nivel` indica profundidad. Neo4j puede representar la relación
`RESPONDE_A` de forma más natural, pero esta interfaz usa MySQL.
- MongoDB no necesita claves foráneas ni JOIN para mostrar documentos secundarios:
ambas partes quedan dentro del mismo documento de especie.

## Instalación y ejecución

Desde la raíz del proyecto:

```bash
docker compose up -d mysqllab mongo
cd Pregunta6
pip install -r app/requirements.txt
PYTHONPATH=. streamlit run streamlit_app.py
```

Ejecutar primero `Pregunta6/Pregunta6.sql` en la base `AquaLife` si el procedimiento,
la tabla de auditoría o el trigger todavía no existen. Para cargar el modelo y datos
de MongoDB, ejecutar también `Pregunta5/mongo/01_modelo_y_datos.js`.
La pestaña de conversaciones requiere las tablas de Pregunta 4; ejecutar
`Pregunta4/mysql/01_esquema.sql` y luego `Pregunta4/mysql/02_datos_prueba.sql` en
`AquaLife`. El segundo archivo reinicia los datos de demostración de conversaciones.

## Pruebas

Desde la raíz del proyecto:

```bash
PYTHONPATH=Pregunta6 python -m pytest Pregunta6/app/tests -q
```
