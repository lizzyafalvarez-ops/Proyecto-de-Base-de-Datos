from datetime import date

import mysql.connector
import pandas as pd
import streamlit as st
from database.mongo_client import get_database
from database.mysql_client import call_procedure, execute, fetch
from pymongo.errors import PyMongoError

st.set_page_config(page_title="AquaLife", page_icon="🐟", layout="wide")

st.title("AquaLife")
st.caption(
    "Panel básico para consultas, usuarios, conversaciones, especies y productos"
)

consultas = {
    "3a. Reacciones por publicación": """
        SELECT p.IDPub, p.Texto, u.IDU AS IDAutor,
               u.Nombre AS NombreAutor, u.Email AS EmailAutor,
               COUNT(r.IDPub) AS TotalReacciones
        FROM Publicacion p
        INNER JOIN Usuario u ON p.IDU = u.IDU
        LEFT JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY p.IDPub, p.Texto, u.IDU, u.Nombre, u.Email
        ORDER BY TotalReacciones DESC, p.IDPub ASC
    """,
    "3b. Publicaciones mejor recibidas": """
        SELECT p.IDPub, p.Texto, u.IDU AS IDAutor,
               u.Nombre AS NombreAutor, u.Email AS EmailAutor,
               SUM(CASE WHEN r.Tipo IN ('Me gusta', 'Me encanta', 'Me divierte')
                        THEN 1 ELSE 0 END) AS TotalPositivas,
               SUM(CASE WHEN r.Tipo IN ('Me enoja', 'Me entristece')
                        THEN 1 ELSE 0 END) AS TotalNegativas,
               COUNT(*) AS TotalReacciones
        FROM Publicacion p
        INNER JOIN Usuario u ON p.IDU = u.IDU
        INNER JOIN Reaccionar r ON r.IDPub = p.IDPub
        GROUP BY p.IDPub, p.Texto, u.IDU, u.Nombre, u.Email
        HAVING TotalPositivas > TotalNegativas
        ORDER BY TotalReacciones DESC, p.IDPub ASC
    """,
    "3c. Distribución de edades": """
        WITH edades AS (
            SELECT IDU,
                   TIMESTAMPDIFF(YEAR, FechaDeNacimiento, '2026-01-01') AS Edad
            FROM Usuario
            WHERE FechaDeNacimiento <= '2026-01-01'
        ), rangos AS (
            SELECT FLOOR((Edad - 1) / 10) * 10 + 1 AS Desde,
                   FLOOR((Edad - 1) / 10) * 10 + 10 AS Hasta
            FROM edades
            WHERE Edad >= 1
        )
        SELECT CONCAT(Desde, '-', Hasta) AS RangoEdad,
               COUNT(*) AS Cantidad,
               ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM rangos), 2)
                   AS Porcentaje
        FROM rangos
        GROUP BY Desde, Hasta
        ORDER BY Desde
    """,
    "3d. Especies populares por tipo de agua": """
        WITH contrib AS (
            SELECT ta.IDTA, ta.Tipo AS TipoAgua, e.IDProd,
                   e.NombreComun, e.Categoria, COUNT(*) AS TotalContribuciones
            FROM Contribucion c
            INNER JOIN Especie e ON e.IDProd = c.IDProd
            INNER JOIN TipoAgua ta ON ta.IDTA = e.IDTA
            GROUP BY ta.IDTA, ta.Tipo, e.IDProd, e.NombreComun, e.Categoria
        ), ranking AS (
            SELECT contrib.*,
                   ROW_NUMBER() OVER (
                       PARTITION BY IDTA
                       ORDER BY TotalContribuciones DESC, NombreComun
                   ) AS posicion,
                   SUM(TotalContribuciones) OVER (PARTITION BY IDTA)
                       AS TotalTipoAgua
            FROM contrib
        )
        SELECT TipoAgua, TotalTipoAgua, NombreComun AS Especie,
               Categoria, TotalContribuciones,
               ROUND(TotalContribuciones * 100.0 / TotalTipoAgua, 2)
                   AS Porcentaje
        FROM ranking
        WHERE posicion = 1
        ORDER BY TotalTipoAgua DESC, TipoAgua
    """,
    "3e. Vendedores mejor calificados": """
        SELECT ventas.IDUV AS IDVendedor, u.Nombre AS NombreVendedor,
               u.Email AS EmailVendedor,
               u.DireccionParticular AS DireccionVendedor,
               ventas.TotalProductosVendidos, ventas.CalificacionPromedio
        FROM (
            SELECT IDUV, SUM(Cantidad) AS TotalProductosVendidos,
                   ROUND(AVG(Puntuacion), 2) AS CalificacionPromedio
            FROM Compra
            WHERE Puntuacion IS NOT NULL
            GROUP BY IDUV
        ) ventas
        INNER JOIN Usuario u ON u.IDU = ventas.IDUV
        ORDER BY ventas.CalificacionPromedio DESC, ventas.IDUV ASC
        LIMIT 5
    """,
}

consultas_tab, perfil_tab, conversaciones_tab, especies_tab, productos_tab = st.tabs(
    [
        "Consultas",
        "Perfil y actividad",
        "Conversaciones",
        "Especies",
        "Productos",
    ]
)

with consultas_tab:
    st.subheader("Consultas anteriores")
    nombre_consulta = st.selectbox("Seleccione una consulta", list(consultas))

    if st.button("Ejecutar consulta", key="ejecutar_consulta"):
        try:
            resultado = fetch(consultas[nombre_consulta])
            st.dataframe(resultado, width="stretch")
        except mysql.connector.Error as error:
            st.error(f"No se pudo ejecutar la consulta: {error}")

with perfil_tab:
    st.subheader("Perfil y actividad")
    usuarios = fetch("SELECT IDU, Nombre, Email FROM Usuario ORDER BY IDU")

    if usuarios.empty:
        st.warning("No hay usuarios registrados.")
    else:
        opciones = {
            f"{fila['IDU']} - {fila['Nombre']}": int(fila["IDU"])
            for _, fila in usuarios.iterrows()
        }
        usuario_texto = st.selectbox("Usuario", list(opciones))

        col1, col2 = st.columns(2)
        with col1:
            fecha_inicio = st.date_input("Desde", date(2026, 1, 1))
        with col2:
            fecha_fin = st.date_input("Hasta", date.today())

        if st.button("Analizar actividad", key="analizar_usuario"):
            if fecha_inicio > fecha_fin:
                st.error("La fecha inicial no puede ser posterior a la final.")
            else:
                try:
                    resultado = call_procedure(
                        (opciones[usuario_texto], fecha_inicio, fecha_fin),
                    )
                    if resultado.empty:
                        st.info("El procedimiento no devolvió filas.")
                    else:
                        metricas = resultado.iloc[0]
                        columnas = st.columns(4)
                        for columna, etiqueta, campo in zip(
                            columnas,
                            [
                                "Publicaciones",
                                "Reacciones recibidas",
                                "Comentarios",
                                "Compras",
                            ],
                            [
                                "TotalPublicaciones",
                                "ReaccionesRecibidas",
                                "TotalComentarios",
                                "TotalCompras",
                            ],
                        ):
                            columna.metric(etiqueta, int(metricas[campo]))
                        st.dataframe(resultado, width="stretch")
                except mysql.connector.Error as error:
                    st.error(
                        "No se pudo analizar al usuario. Verifique que "
                        "`sp_analisis_usuario` exista en MySQL. " + str(error)
                    )

with conversaciones_tab:
    st.subheader("Conversaciones")

    try:
        publicaciones = fetch("""
            SELECT IDPub, CONCAT(IDPub, ' - ', LEFT(Texto, 50)) AS Nombre
            FROM Publicacion
            WHERE Texto IS NOT NULL
            ORDER BY IDPub DESC
            LIMIT 100
        """)

        if publicaciones.empty:
            st.warning("No hay publicaciones disponibles.")
        else:
            publicacion_opciones = dict(
                zip(publicaciones["Nombre"], publicaciones["IDPub"])
            )
            publicacion_texto = st.selectbox(
                "Publicación", list(publicacion_opciones), key="pub_conversacion"
            )
            id_publicacion = int(publicacion_opciones[publicacion_texto])

            usuarios = fetch("SELECT IDU, Nombre FROM Usuario ORDER BY IDU")
            usuario_opciones = {
                f"{fila['IDU']} - {fila['Nombre']}": int(fila["IDU"])
                for _, fila in usuarios.iterrows()
            }

            raices = fetch(
                """
                SELECT IDComentario, Comentario
                FROM Comentar
                WHERE IDPub = %s AND IDComentarioPadre IS NULL
                ORDER BY IDComentario DESC
            """,
                (id_publicacion,),
            )

            if raices.empty:
                st.info("Esta publicación todavía no tiene conversaciones.")
                usuario_comentario = st.selectbox(
                    "Usuario", list(usuario_opciones), key="usuario_comentario"
                )
                comentario_raiz = st.text_area("Nuevo comentario", max_chars=400)
                if st.button("Crear conversación"):
                    if not comentario_raiz.strip():
                        st.error("El comentario no puede estar vacío.")
                    else:
                        execute(
                            """
                            INSERT INTO Comentar
                                (IDComentarioPadre, IDU, IDPub, Comentario, Fecha)
                            VALUES (NULL, %s, %s, %s, CURDATE())
                        """,
                            (
                                usuario_opciones[usuario_comentario],
                                id_publicacion,
                                comentario_raiz.strip(),
                            ),
                        )
                        st.success("Conversación creada.")
                        st.rerun()
            else:
                raices_opciones = {
                    f"{fila['IDComentario']} - {fila['Comentario']}": int(
                        fila["IDComentario"]
                    )
                    for _, fila in raices.iterrows()
                }
                conversacion = st.selectbox(
                    "Conversación", list(raices_opciones), key="conversacion"
                )
                id_raiz = raices_opciones[conversacion]
                hilo = fetch(
                    """
                    WITH RECURSIVE Conversacion AS (
                        SELECT c.IDComentario, c.IDComentarioPadre, c.IDU,
                               c.Comentario, c.Fecha, 0 AS Nivel
                        FROM Comentar c
                        WHERE c.IDComentario = %s AND c.IDPub = %s
                        UNION ALL
                        SELECT c.IDComentario, c.IDComentarioPadre, c.IDU,
                               c.Comentario, c.Fecha, conv.Nivel + 1
                        FROM Comentar c
                        JOIN Conversacion conv
                          ON c.IDComentarioPadre = conv.IDComentario
                        WHERE c.IDPub = %s
                    )
                    SELECT conv.IDComentario, conv.IDComentarioPadre,
                           u.Nombre AS Usuario, conv.Nivel,
                           conv.Comentario, conv.Fecha
                    FROM Conversacion conv
                    JOIN Usuario u ON u.IDU = conv.IDU
                    ORDER BY conv.Nivel, conv.IDComentario
                """,
                    (id_raiz, id_publicacion, id_publicacion),
                )

                st.dataframe(hilo, width="stretch")

                comentarios = {
                    int(fila["IDComentario"]): fila["Comentario"]
                    for _, fila in hilo.iterrows()
                }
                padre_texto = st.selectbox(
                    "Responder a",
                    [
                        f"{id_comentario} - {comentarios[id_comentario]}"
                        for id_comentario in comentarios
                    ],
                )

                usuario_comentario = st.selectbox(
                    "Usuario", list(usuario_opciones), key="usuario_comentario"
                )
                texto_comentario = st.text_area("Comentario", max_chars=400)

                if st.button("Publicar comentario"):
                    if not texto_comentario.strip():
                        st.error("El comentario no puede estar vacío.")
                    else:
                        id_padre = int(padre_texto.split(" - ", 1)[0])
                        execute(
                            """
                            INSERT INTO Comentar
                                (IDComentarioPadre, IDU, IDPub, Comentario, Fecha)
                            VALUES (%s, %s, %s, %s, CURDATE())
                        """,
                            (
                                id_padre,
                                usuario_opciones[usuario_comentario],
                                id_publicacion,
                                texto_comentario.strip(),
                            ),
                        )
                        st.success("Comentario publicado.")
                        st.rerun()
    except mysql.connector.Error as error:
        st.error(f"No se pudieron cargar las conversaciones: {error}")

with especies_tab:
    st.subheader("Especies")

    nombre = st.text_input("Buscar por nombre común o científico")
    categoria = st.text_input("Filtrar por categoría")

    try:
        client, db = get_database()
        try:
            filtros = {}
            if nombre.strip():
                filtros["$or"] = [
                    {"nombreComun": {"$regex": nombre.strip(), "$options": "i"}},
                    {"nombreCientifico": {"$regex": nombre.strip(), "$options": "i"}},
                ]
            if categoria.strip():
                filtros["categoria"] = {"$regex": categoria.strip(), "$options": "i"}

            documentos = list(db.fichas_especie.find(filtros).limit(50))
            for documento in documentos:
                documento.pop("_id", None)

            if not documentos:
                st.info("No se encontraron especies.")
            else:
                nombres = {
                    documento["nombreComun"]: documento for documento in documentos
                }
                seleccion = st.selectbox("Seleccione una especie", list(nombres))
                documento = nombres[seleccion]

                col1, col2 = st.columns([1, 2])
                with col1:
                    st.markdown(
                        f"**Nombre científico:** {documento.get('nombreCientifico', '')}"
                    )
                    st.markdown(f"**Categoría:** {documento.get('categoria', '')}")
                    st.markdown(f"**Tipo de agua:** {documento.get('tipoAgua', '')}")
                    st.markdown(f"**Temporada:** {documento.get('temporada', '')}")
                with col2:
                    st.markdown("**Ficha de especie**")
                    ficha = {
                        clave: valor
                        for clave, valor in documento.items()
                        if clave != "documentosSecundarios"
                    }
                    st.json(ficha)

                    st.markdown("**Documentos embebidos**")
                    st.json(documento.get("documentosSecundarios", []))

                    referenciados = list(
                        db.documentos_secundarios.find(
                            {"IDProd": documento["IDProd"]}
                        ).sort([("tipo", 1), ("fecha", 1)])
                    )
                    for secundario in referenciados:
                        secundario.pop("_id", None)
                    st.markdown("**Documentos referenciados**")
                    if referenciados:
                        st.dataframe(pd.DataFrame(referenciados), width="stretch")
                    else:
                        st.info("No hay documentos referenciados para esta especie.")
        finally:
            client.close()
    except PyMongoError as error:
        st.error(f"No se pudo consultar MongoDB: {error}")

with productos_tab:
    st.subheader("Productos")

    try:
        productos = fetch("SELECT IDProd, Nombre, Precio FROM Producto ORDER BY IDProd")
        if productos.empty:
            st.warning("No hay productos registrados.")
        else:
            opciones = {
                f"{fila['IDProd']} - {fila['Nombre']} ({fila['Precio']:.2f})": int(
                    fila["IDProd"]
                )
                for _, fila in productos.iterrows()
            }
            seleccionado = st.selectbox(
                "Producto", list(opciones), key="producto_precio"
            )
            id_producto = opciones[seleccionado]

            actual = productos.loc[productos["IDProd"] == id_producto, "Precio"].iloc[0]
            nuevo_precio = st.number_input(
                "Nuevo precio",
                min_value=0.01,
                value=float(actual),
                step=0.50,
            )

            if st.button("Actualizar precio"):
                if nuevo_precio <= 0:
                    st.error("El precio debe ser mayor que cero.")
                else:
                    execute(
                        "UPDATE Producto SET Precio = %s WHERE IDProd = %s",
                        (nuevo_precio, id_producto),
                    )
                    st.success(
                        "Precio actualizado. El trigger registró el cambio si hubo una modificación real."
                    )

            historial = fetch(
                """
                  SELECT IDAuditoria, IDProd, PrecioAnterior, PrecioNuevo,
                      FechaEvento, UsuarioDB
                  FROM Pregunta6_AuditoriaProducto
                WHERE IDProd = %s
                  ORDER BY FechaEvento DESC
            """,
                (id_producto,),
            )

            st.markdown("**Historial de cambios**")
            if historial.empty:
                st.info("Este producto todavía no tiene cambios registrados.")
            else:
                st.dataframe(historial, width="stretch")
    except mysql.connector.Error as error:
        st.error(f"No se pudo actualizar o consultar productos: {error}")
