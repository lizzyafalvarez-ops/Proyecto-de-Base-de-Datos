#!/usr/bin/env python3
"""Genera el PDF explicativo de la consulta 3i (patrones anómalos en vendedores)."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted,
    ListFlowable, ListItem, HRFlowable
)
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT

doc = SimpleDocTemplate(
    "/home/lizzy/Escritorio/informes/consulta_3i_explicacion.pdf",
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm,
    title="Consulta 3i - Detección de patrones anómalos en vendedores",
    author="Científico de Datos - Proyecto AquaLife",
)

estilos = getSampleStyleSheet()

titulo_est = ParagraphStyle(
    "Titulo", parent=estilos["Title"],
    fontSize=18, spaceAfter=14, textColor=colors.HexColor("#1a3a5c"),
    alignment=TA_CENTER,
)
subtitulo_est = ParagraphStyle(
    "Subtitulo", parent=estilos["Normal"],
    fontSize=12, spaceAfter=8, textColor=colors.HexColor("#2c5f8a"),
    alignment=TA_CENTER,
)
seccion_est = ParagraphStyle(
    "Seccion", parent=estilos["Heading2"],
    fontSize=13, spaceBefore=14, spaceAfter=6,
    textColor=colors.HexColor("#1a3a5c"),
    borderPadding=(0,0,2,0),
)
cuerpo_est = ParagraphStyle(
    "Cuerpo", parent=estilos["Normal"],
    fontSize=10, leading=14, alignment=TA_JUSTIFY, spaceAfter=6,
)
codigo_est = ParagraphStyle(
    "Codigo", parent=estilos["Code"],
    fontName="Courier", fontSize=8, leading=10,
    backColor=colors.HexColor("#f4f4f4"),
    borderColor=colors.HexColor("#cccccc"),
    borderWidth=0.5,
    borderPadding=6,
    spaceBefore=4, spaceAfter=8,
)
bullet_est = ParagraphStyle(
    "Bullet", parent=estilos["Normal"],
    fontSize=10, leading=14, alignment=TA_JUSTIFY, spaceAfter=3,
    leftIndent=10,
)

elementos = []

elementos.append(Paragraph("Consulta 3i", titulo_est))
elementos.append(Paragraph("Detección de patrones de comportamiento anómalo en vendedores", subtitulo_est))
elementos.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a5c"), spaceAfter=10))

elementos.append(Paragraph("1. Contexto y objetivo", seccion_est))
elementos.append(Paragraph(
    "La orientación del proyecto pide (inciso <b>3.i</b>) realizar un análisis de detección de patrones de "
    "comportamiento anómalo en vendedores. La venta de especies vivas hace crítica la reputación del vendedor, "
    "por lo que es prioritario identificar vendedores con patrones de venta sospechosos. Se deben evaluar cuatro "
    "evidencias específicas y, para cada vendedor sospechoso, generar un <b>índice de sospecha ponderado</b> "
    "junto con las evidencias detectadas.", cuerpo_est))

elementos.append(Paragraph("2. Qué hace la consulta", seccion_est))
elementos.append(Paragraph(
    "La consulta recorre la tabla <b>Compra</b> (que registra cada venta con vendedor <i>IDUV</i>, comprador "
    "<i>IDUC</i>, producto <i>IDProd</i>, fecha, precio y puntuación) y produce un listado de vendedores "
    "sospechosos ordenados de mayor a menor índice de sospecha. Para cada uno devuelve:", cuerpo_est))
evidencias = ListFlowable(
    [
        ListItem(Paragraph("ID del vendedor y nombre.", bullet_est), value="circle"),
        ListItem(Paragraph("Índice de sospecha (0 a 100), ponderado por las cuatro evidencias.", bullet_est), value="circle"),
        ListItem(Paragraph("Reporte de evidencias concatenado, limitado a 500 caracteres.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(evidencias)

elementos.append(Paragraph("3. Estructura de los CTEs (paso a paso)", seccion_est))

elementos.append(Paragraph("3.1 CTE <i>_resumen_ventas</i>", seccion_est))
elementos.append(Paragraph(
    "Agrupa las compras por vendedor, producto, año y mes, calculando <i>precio_min</i> y <i>precio_max</i>. "
    "Es la base para detectar variaciones de precio > 30 % dentro del mismo mes (evidencia 1). "
    "<b>Nota de corrección:</b> el archivo original referenciaba este CTE sin definirlo, lo que hacía que la "
    "consulta fallara. Se añadió su definición al inicio del bloque <i>WITH</i>.", cuerpo_est))
elementos.append(Preformatted(
    "_resumen_ventas AS (\n"
    "    SELECT IDUV, IDProd, YEAR(Fecha) AS anio, MONTH(Fecha) AS mes,\n"
    "           MIN(Precio) AS precio_min, MAX(Precio) AS precio_max\n"
    "    FROM Compra\n"
    "    GROUP BY IDUV, IDProd, YEAR(Fecha), MONTH(Fecha)\n"
    ")", style=codigo_est))

elementos.append(Paragraph("3.2 Evidencia 1 - Variación de precios > 30 %", seccion_est))
elementos.append(Paragraph(
    "Para cada vendedor-producto-mes con <i>precio_min &gt; 0</i>, calcula la variación relativa "
    "(precio_max - precio_min) / precio_min. Si supera el 30 %, se registra el producto y el mes en el detalle. "
    "Se agrupan los productos afectados por vendedor con <i>GROUP_CONCAT</i>.", cuerpo_est))

elementos.append(Paragraph("3.3 Evidencia 2 - Calificaciones polarizadas", seccion_est))
elementos.append(Paragraph(
    "Identifica productos por vendedor con al menos 5 calificaciones donde: ≥ 30 % son nota 1, ≥ 30 % son nota 5, "
    "y ≤ 20 % son notas intermedias (2, 3, 4). Este patrón puede indicar envíos inconsistentes de ejemplares vivos.", cuerpo_est))

elementos.append(Paragraph("3.4 Evidencia 3 - Compradores 'fantasma'", seccion_est))
elementos.append(Paragraph(
    "Detecta compradores que solo adquirieron un producto distinto en toda la plataforma (<i>COUNT(DISTINCT IDProd) = 1</i>). "
    "Luego, por vendedor, mide qué proporción de sus clientes son de este tipo. Se marca como sospechoso al vendedor "
    "que tenga ≥ 5 clientes y donde ≥ 80 % de ellos compraron solo un producto (posible manipulación).", cuerpo_est))

elementos.append(Paragraph("3.5 Evidencia 4 - Patrón distinto a la competencia", seccion_est))
elementos.append(Paragraph(
    "Calcula, por producto y vendedor, el precio promedio, unidades totales y puntuación promedio. Luego, para cada "
    "vendedor-producto, compara sus métricas contra el promedio de los <i>otros vendedores</i> del mismo producto "
    "(excluyéndolo a él). Se detecta anomalía si:", cuerpo_est))
anomalias = ListFlowable(
    [
        ListItem(Paragraph("El precio difiere más de un 30 % del promedio de los demás vendedores.", bullet_est), value="circle"),
        ListItem(Paragraph("El volumen de ventas es más del doble o menos de la mitad del promedio de los demás.", bullet_est), value="circle"),
        ListItem(Paragraph("La puntuación promedio difiere en ≥ 1.5 puntos del promedio de los demás.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(anomalias)

elementos.append(Paragraph("3.6 Consolidado - Índice de sospecha", seccion_est))
elementos.append(Paragraph(
    "Se combina todo en el CTE <i>auditoría</i> haciendo <i>LEFT JOIN</i> de las cuatro alertas sobre la tabla "
    "<i>Usuario</i>. El índice de sospecha es ponderado:", cuerpo_est))
pesos = Table(
    [
        ["Evidencia", "Peso"],
        ["Precio atípico (> 30 % variación)", "30"],
        ["Calificaciones polarizadas", "25"],
        ["Compradores fantasma (≥ 80 % un producto)", "20"],
        ["Patrón distinto a la competencia", "25"],
        ["Total máximo", "100"],
    ],
    colWidths=[11*cm, 4*cm],
)
pesos.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef3f8")]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbbbbb")),
    ("ALIGN", (1,0), (1,-1), "CENTER"),
    ("TOPPADDING", (0,0), (-1,-1), 4),
    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
]))
elementos.append(pesos)
elementos.append(Spacer(1, 8))
elementos.append(Paragraph(
    "Solo se devuelven vendedores con <i>índice de sospecha &gt; 0</i>, ordenados descendente por índice y luego por nombre. "
    "El reporte de evidencias concatena las alertas activas precedidas por etiquetas como <i>[PRECIOS]</i>, "
    "<i>[CALIFICACIONES]</i>, <i>[CLIENTES]</i>, <i>[COMPETENCIA]</i>, truncado a 500 caracteres.", cuerpo_est))

elementos.append(Paragraph("4. Decisiones de diseño y por qué no otras opciones", seccion_est))

decisiones = [
    ("Uso de CTEs encadenados (<i>WITH</i>)",
     "Permite dividir el problema en cuatro evidencias independientes y luego consolidarlas. Alternativa: usar subconsultas anidadas o tablas temporales. Se eligieron CTEs por legibilidad, mantenibilidad y porque evitan crear objetos persistentes en la base de datos."),
    ("Ponderación del índice (30/25/20/25)",
     "Refleja la gravedad relativa de cada evidencia. La variación de precio y el patrón contra la competencia se ponderan más alto (30 y 25) porque son indicadores más directos de posible manipulación de mercado. Alternativa: índice simple sin ponderar o pesos iguales; se rechazó porque no distingue la importancia de cada señal."),
    ("Umbral de > 30 % para variación de precio",
     "Es el umbral explícito que pide la orientación. Alternativa: umbrales más bajos o dinámicos; se rechazó para mantener fidelidad al enunciado."),
    ("Umbral de ≥ 80 % de compradores fantasma y ≥ 5 clientes totales",
     "Evita marcar como sospechoso a vendedores con muy pocas ventas donde un solo cliente 'fantasma' distorsionaría el porcentaje. Alternativa: solo porcentaje; se rechazó porque sería poco estadísticamente robusto."),
    ("Comparación contra el promedio de otros vendedores por producto",
     "Detecta outliers dentro de un mismo producto, lo cual es más justo que comparar entre productos distintos (que tienen precios y volúmenes intrínsecamente diferentes). Alternativa: comparar contra el promedio global de todos los productos; se rechazó porque no tendría sentido comparar un pez exótico con un filtro de cascada."),
    ("Exclusión de bloques de depuración con IDs hardcodeados",
     "El archivo original contenía ~25 consultas sueltas con IDs fijos (1316, 1552, 345, 363, 205) usadas para depuración. Se eliminaron porque no pertenecen a la consulta final y harían que el script falle o devuelva resultados sin sentido en otra base de datos."),
    ("Corrección de <i>_resumen_ventas</i> no definido",
     "El original referenciaba este CTE sin declararlo, lo cual provocaba un error de consulta. Se añadió su definición completa."),
    ("Límite de 500 caracteres en <i>reporte_evidencias</i>",
     "Evita celdas excesivamente largas en la salida. Alternativa: no limitar; se rechazó por legibilidad en la tabla de resultados."),
]
for titulo, desc in decisiones:
    elementos.append(Paragraph(f"<b>{titulo}.</b> {desc}", cuerpo_est))

elementos.append(Paragraph("5. Limitaciones consideradas", seccion_est))
elementos.append(Paragraph(
    "• La consulta asume que <i>Compra.Precio</i> refleja el precio de venta registrado por el vendedor. "
    "Si los precios cambian con el tiempo sin registro histórico, la detección se limita al snapshot de la tabla.<br/>"
    "• Las puntuaciones nulas (<i>NULL</i>) se excluyen del análisis de polarización.<br/>"
    "• La evidencia 4 solo se evalúa cuando hay más de un vendedor para el mismo producto (<i>numero_vendedores &gt; 1</i>).", cuerpo_est))

elementos.append(Spacer(1, 12))
elementos.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#999999"), spaceAfter=6))
elementos.append(Paragraph(
    "Generado automáticamente como parte del proceso de revisión del proyecto AquaLife. "
    "Este documento acompaña al archivo <i>consulta_i.sql</i> corregido para commit.", estilos["Normal"]))

doc.build(elementos)
print("PDF generado: Pregunta3/consulta_3i_explicacion.pdf")
