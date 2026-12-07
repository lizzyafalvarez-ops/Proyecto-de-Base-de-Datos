# Pregunta 6

Aplicación web básica desarrollada con Streamlit para consultar y modificar los datos de AquaLife.

## Ejecutar

```bash
cd Proyecto-de-Base-de-Datos
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
docker compose up -d --build mysqllab mongo
docker exec -i aqualife_mysql mysql -uroot -proot AquaLife < Pregunta6/Pregunta6.sql
./.venv/bin/python Pregunta5/mongo/tarea5.py --limit 5
./.venv/bin/streamlit run Pregunta6/app.py
```

La carga de MongoDB elimina y reemplaza los documentos de prueba en sus dos
colecciones. Ejecútela solo cuando quieras volver a generar esos datos.

Si una base antigua no tiene `Publicacion.Fecha`, el script agrega la columna y
asigna `2026-01-01` a las publicaciones existentes, ya que el esquema anterior
no guardaba su fecha real.

## Organización

- `app.py`: interfaz completa y pestañas principales.
- `database/mysql_client.py`: conexión y operaciones con MySQL.
- `database/mongo_client.py`: conexión con MongoDB.
- `Pregunta6.sql`: procedimiento de análisis y trigger de auditoría.

## Cómo explicarla

- Streamlit dibuja cinco pestañas a partir de `app.py`.
- `fetch` consulta MySQL y devuelve filas para mostrarlas en una tabla.
- `execute` inserta comentarios o actualiza un precio y confirma el cambio.
- `call_procedure` pide a MySQL que ejecute el procedimiento de análisis.
- La pestaña de especies lee documentos de MongoDB.
- El trigger de MySQL guarda automáticamente cada cambio de precio en la tabla de auditoría.

## Funcionalidades

- Consultas SQL permitidas en una lista fija.
- Perfil y actividad de un usuario mediante `sp_analisis_usuario`.
- Navegación de comentarios jerárquicos e inserción de respuestas.
- Exploración de fichas de especies desde MongoDB.
- Actualización de precios y consulta del historial generado por el trigger.
