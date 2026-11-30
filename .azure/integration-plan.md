# AquaLife Integration Results

## Start commands

- Databases: `docker compose up -d --build mysqllab mongo`
- AquaLife Streamlit:
  `MYSQL_URL='mysql://aqualife_user:aqualife_pass@127.0.0.1:3306/AquaLife' MONGODB_URL='mongodb://admin:password@127.0.0.1:27017/AquaLifeDocs?authSource=admin' uv run --with-requirements app/requirements.txt streamlit run streamlit_app.py --server.headless true --server.address 127.0.0.1 --server.port 8501`

## Manual setup

- Applied `Pregunta4/mysql/01_esquema.sql` and `Pregunta4/mysql/02_datos_prueba.sql`.
- Applied `Pregunta6/Pregunta6.sql` manually.
- Loaded `Pregunta5/mongo/01_modelo_y_datos.js` into the initially empty species collection.
- Created `sp_analisis_usuario`, `Pregunta6_AuditoriaProducto`, and `Pregunta6_producto_precio_au`.
- No seed or fixture files were added.

## Validation evidence

- MySQL ping: `mysqld is alive`.
- MySQL live rows: 2,000 users and 6,000 products.
- Procedure call for user 1 returned 20 activity rows for 2026.
- MongoDB ping: `{ ok: 1 }`; species collection count: 5.
- Streamlit health: `/_stcore/health` returned HTTP 200 with `ok`.
- Streamlit root: `/` returned HTTP 200.
- Pytest: 12 tests passed.
- Live service smoke: allowlist 2,000 rows; 20 conversations; MongoDB Neón filter returned 1 species.
- Reversible write smoke: comment 83 created and deleted; product 1 price changed from 328.30 to 329.30 and restored to 328.30; test audit rows cleaned up.
