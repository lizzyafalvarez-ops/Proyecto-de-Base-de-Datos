"""AquaLife assignment dashboard."""

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from datetime import date

import pandas as pd
import streamlit as st

from config import AppConfig
from db.mongo_client import SpeciesMongoClient
from db.mysql_client import MySQLClient
from db.query_allowlist import QUERIES
from services import conversations, procedures, products, species

st.set_page_config(
    page_title="AquaLife - Panel de análisis",
    page_icon="🐠",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        --primary: #0077B6;
        --primary-dark: #005F8A;
        --text: #1A1A1A;
        --muted: #4B5563;
        --border: #9CA3AF;
        --surface: #FFFFFF;
        --surface-alt: #F3F4F6;
    }

    /* Base clara fija */
    .stApp { background: var(--surface); color: var(--text); }
    [data-testid="stHeader"] { background: var(--surface); }

    /* Texto: solo contenido, NO div/span genericos (rompian botones y menus) */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
    .stMarkdown, .stMarkdown p, .stMarkdown li,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label { color: var(--text) !important; }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }

    /* Metricas */
    [data-testid="stMetricValue"] { color: var(--primary) !important; }
    [data-testid="stMetricLabel"] p { color: var(--muted) !important; }

    /* Pestanas */
    .stTabs [data-baseweb="tab"] p { color: var(--muted) !important; }
    .stTabs [aria-selected="true"] p {
        color: var(--primary) !important;
        font-weight: 600;
    }

    /* Campos de texto, numero, fecha y area de texto */
    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="textarea"] {
        background-color: var(--surface) !important;
        border-color: var(--border) !important;
    }
    [data-baseweb="input"] input,
    [data-baseweb="base-input"] input,
    [data-baseweb="textarea"] textarea,
    .stDateInput input {
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        background-color: var(--surface) !important;
    }
    input::placeholder, textarea::placeholder {
        color: #6B7280 !important;
        -webkit-text-fill-color: #6B7280 !important;
        opacity: 1;
    }
    .stNumberInput button {
        background-color: var(--surface-alt) !important;
        color: var(--text) !important;
    }

    /* Selectbox (cerrado) */
    [data-baseweb="select"] > div {
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        color: var(--text) !important;
    }
    [data-baseweb="select"] span,
    [data-baseweb="select"] div { color: var(--text) !important; }
    [data-baseweb="select"] svg { fill: var(--text) !important; }

    /* Selectbox (lista desplegada) y calendario: viven en un portal */
    [data-baseweb="popover"] [data-baseweb="menu"],
    [data-baseweb="popover"] ul,
    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="calendar"] {
        background-color: var(--surface) !important;
    }
    [data-baseweb="popover"] li,
    [data-baseweb="popover"] [role="option"],
    [data-baseweb="popover"] [role="option"] div,
    [data-baseweb="calendar"] div,
    [data-baseweb="calendar"] button {
        color: var(--text) !important;
    }
    [data-baseweb="popover"] li:hover,
    [data-baseweb="popover"] [role="option"]:hover,
    [data-baseweb="popover"] [aria-selected="true"] {
        background-color: #E0F2FE !important;
    }

    /* Botones: fondo azul y texto blanco (incluye el <p> interno) */
    .stButton > button,
    [data-testid="stFormSubmitButton"] > button,
    .stFormSubmitButton > button {
        background-color: var(--primary) !important;
        border: none !important;
        border-radius: 6px;
    }
    .stButton > button p,
    .stButton > button span,
    [data-testid="stFormSubmitButton"] > button p,
    [data-testid="stFormSubmitButton"] > button span,
    .stFormSubmitButton > button p {
        color: #FFFFFF !important;
    }
    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover,
    .stFormSubmitButton > button:hover {
        background-color: var(--primary-dark) !important;
    }

    /* Formularios */
    [data-testid="stForm"] {
        border: 1px solid #D1D5DB;
        background: var(--surface-alt);
    }

    /* Tablas */
    .stDataFrame { color: var(--text) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

config = AppConfig.from_env()
mysql = MySQLClient(config.mysql_url)
mongo = SpeciesMongoClient(config.mongodb_url)


def show_error(error: Exception) -> None:
    st.error(f"{type(error).__name__}: {error}")


st.title("AquaLife")
st.caption("Panel local de análisis de tareas MySQL y MongoDB")

tab_queries, tab_profile, tab_threads, tab_species, tab_products = st.tabs(
    [
        "Consultas anteriores",
        "Perfil y actividad",
        "Conversaciones",
        "Especies",
        "Productos",
    ]
)

with tab_queries:
    st.subheader("Consultas anteriores")
    selected_key = st.selectbox(
        "Consulta aprobada",
        [query.key for query in QUERIES],
        format_func=lambda key: next(
            (f"{q.key} — {q.title}" for q in QUERIES if q.key == key), key
        ),
    )
    if st.button("Ejecutar consulta", type="primary", key="run_allowlist"):
        try:
            query = next(q for q in QUERIES if q.key == selected_key)
            rows = mysql.fetch_all(query.sql)
            if rows:
                frame = pd.DataFrame(rows)
                st.success(f"{len(rows)} filas obtenidas")
                st.dataframe(frame, use_container_width=True)
                numeric = frame.select_dtypes(include="number")
                if numeric.shape[1] >= 1:
                    st.bar_chart(numeric.set_axis(frame.iloc[:, 0], axis=0))
            else:
                st.info("La consulta no devolvió filas.")
        except Exception as error:
            show_error(error)

    st.caption(
        "Las consultas se leen de Pregunta3/*.sql."
    )

with tab_profile:
    st.subheader("Perfil y actividad")
    col1, col2, col3 = st.columns(3)
    with col1:
        idu = st.number_input("IDU", min_value=1, value=1, step=1)
    with col2:
        start = st.date_input("Desde", value=date.today().replace(month=1, day=1))
    with col3:
        end = st.date_input("Hasta", value=date.today())
    if st.button("Analizar usuario", type="primary", key="analyze_profile"):
        try:
            profile, rows = procedures.get_profile_and_activity(
                mysql, int(idu), start, end
            )
            m1, m2, m3 = st.columns(3)
            m1.metric("Publicaciones", profile.get("TotalPublicaciones", "—"))
            m2.metric("Compras", profile.get("TotalCompras", "—"))
            m3.metric("Gasto", f"${profile.get('MontoGastado', 0):,.2f}")
            st.dataframe(pd.DataFrame([profile]), use_container_width=True)
            if rows:
                st.dataframe(pd.DataFrame(rows), use_container_width=True)
            else:
                st.info("El usuario no tiene actividad registrada en ese rango.")
        except Exception as error:
            show_error(error)

with tab_threads:
    st.subheader("Conversaciones")
    try:
        conversation_rows = conversations.list_conversations(mysql)
        if not conversation_rows:
            st.info("No hay conversaciones disponibles.")
        else:
            st.dataframe(pd.DataFrame(conversation_rows), use_container_width=True)
            conversation_id = st.selectbox(
                "Conversación",
                [int(row["IDConv"]) for row in conversation_rows],
                format_func=lambda value: next(
                    f"{row['IDConv']} — {row['Titulo']} ({row['Estado']})"
                    for row in conversation_rows
                    if row["IDConv"] == value
                ),
            )
            try:
                thread = conversations.get_thread(mysql, conversation_id)
                if thread:
                    for row in thread:
                        indent = "　" * int(row["Nivel"])
                        st.markdown(
                            f"{indent}**{row['Nombre']}** · "
                            f"{row['Fecha']}  \n{indent}{row['Texto']}"
                        )
                else:
                    st.info("La conversación no tiene comentarios.")
            except Exception as error:
                show_error(error)

            with st.form("new_comment"):
                user_id = st.number_input("IDU", min_value=1, value=1, step=1)
                parent_id = st.number_input(
                    "ID comentario padre (0 para raíz)",
                    min_value=0,
                    value=0,
                    step=1,
                )
                text = st.text_area("Comentario", max_chars=400)
                submitted = st.form_submit_button("Publicar comentario")
                if submitted:
                    try:
                        inserted = conversations.create_comment(
                            mysql,
                            conversation_id,
                            int(user_id),
                            int(parent_id) if parent_id else None,
                            text,
                        )
                        st.success(
                            f"Comentario insertado correctamente "
                            f"(ID {inserted['IDComentario']}). "
                            "Seleccione otra conversación y vuelva para verlo."
                        )
                    except Exception as error:
                        show_error(error)
    except Exception as error:
        show_error(error)

with tab_species:
    st.subheader("Especies")
    col1, col2, col3 = st.columns(3)
    with col1:
        search_text = st.text_input("Nombre")
    with col2:
        category = st.selectbox(
            "Categoría",
            ["", "Pez", "Planta Acuática", "Invertebrado", "Coral"],
        )
    with col3:
        water = st.selectbox("Tipo de agua", ["", "Agua dulce tropical", "Agua salada"])
    if st.button("Buscar especies", type="primary", key="search_species"):
        try:
            filters = species.build_species_filter(search_text, category, water)
            records = mongo.find_species(filters)
            if not records:
                st.info("No se encontraron especies.")
            else:
                frame_rows = []
                for record in records:
                    primary = record["documento_principal"]
                    frame_rows.append(
                        {
                            "Nombre común": primary.get("nombre_comun"),
                            "Nombre científico": primary.get("nombre_cientifico"),
                            "Categoría": primary.get("categoria"),
                            "Tanque mínimo": primary.get("litros_minimos_tanque"),
                            "Tipo de agua": primary.get("tipo_agua"),
                        }
                    )
                st.dataframe(pd.DataFrame(frame_rows), use_container_width=True)
                st.caption(f"{len(records)} especie(s) encontrada(s)")
        except Exception as error:
            show_error(error)

with tab_products:
    st.subheader("Productos y auditoría")
    try:
        product_rows = products.list_products(mysql)
        if product_rows:
            st.dataframe(pd.DataFrame(product_rows), use_container_width=True)
        else:
            st.info("No hay productos registrados.")
    except Exception as error:
        show_error(error)

    try:
        audit_rows = products.get_audit(mysql)
        if audit_rows:
            st.dataframe(pd.DataFrame(audit_rows), use_container_width=True)
        else:
            st.caption("Sin registros de auditoría; ejecute Pregunta6/Pregunta6.sql.")
    except Exception:
        st.warning(
            "La auditoría aún no está configurada. "
            "Revise y ejecute manualmente Pregunta6/Pregunta6.sql."
        )

    if product_rows:
        with st.form("update_price"):
            product_id = st.selectbox(
                "Producto",
                [int(row["IDProd"]) for row in product_rows],
                format_func=lambda value: next(
                    f"{row['IDProd']} — {row['Nombre']} (${row['Precio']})"
                    for row in product_rows
                    if row["IDProd"] == value
                ),
            )
            new_price = st.number_input(
                "Nuevo precio",
                min_value=0.01,
                max_value=1000000.0,
                value=1.0,
                step=0.50,
                format="%.2f",
            )
            submitted = st.form_submit_button("Actualizar precio")
            if submitted:
                try:
                    result = products.update_price(mysql, int(product_id), new_price)
                    st.success(
                        f"Precio actualizado a {result['PrecioNuevo']} "
                        "y auditoría confirmada."
                    )
                    st.rerun()
                except Exception as error:
                    show_error(error)
