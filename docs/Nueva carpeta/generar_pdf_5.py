#!/usr/bin/env python3
"""Genera el PDF explicativo de la Pregunta 5 (documentación jerárquica de especies)."""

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
    "/home/lizzy/Escritorio/informes/consulta_5_explicacion.pdf",
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm,
    title="Pregunta 5 - Documentación jerárquica de especies",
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

elementos.append(Paragraph("Pregunta 5", titulo_est))
elementos.append(Paragraph("Documentación jerárquica de especies", subtitulo_est))
elementos.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a5c"), spaceAfter=10))

elementos.append(Paragraph("1. Contexto y objetivo", seccion_est))
elementos.append(Paragraph(
    "La orientación del proyecto pide (tarea 5) implementar un sistema de documentación jerárquica para las especies de AquaLife. "
    "Cada especie debe tener asociado un documento principal (Ficha de Especie) con información esencial y cuidados necesarios, "
    "además de múltiples documentos secundarios que complementan la información:", cuerpo_est))
documentos_sec = ListFlowable(
    [
        ListItem(Paragraph("<b>Certificado Sanitario:</b> información sobre el estado de salud y ausencia de parásitos o enfermedades.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Guía de Alimentación Estacional:</b> instrucciones específicas de alimentación según la temporada del año.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Manual de Tratamiento de Enfermedades:</b> procedimientos para prevenir y tratar enfermedades comunes (ich, hongos, parásitos, etc.).", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Historial de Crecimiento:</b> registro del desarrollo esperado del ejemplar en diferentes etapas.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Análisis de Agua:</b> especificaciones detalladas sobre los parámetros de agua requeridos (pH, dureza, temperatura, amoníaco, nitritos, nitratos).", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(documentos_sec)

elementos.append(Paragraph("2. Elección del modelo de datos: MongoDB (Documental)", seccion_est))
elementos.append(Paragraph(
    "Se seleccionó MongoDB como modelo de datos para esta tarea. Esta decisión se justifica por las siguientes razones:", cuerpo_est))
justificaciones = ListFlowable(
    [
        ListItem(Paragraph("<b>Estructuras variables:</b> los documentos secundarios tienen campos distintos entre sí (un certificado sanitario no tiene los mismos campos que un análisis de agua). MongoDB permite almacenar documentos con esquemas flexibles sin forzar una estructura común a todos.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Organización jerárquica:</b> la ficha principal y sus documentos secundarios forman una unidad natural que se modela como un único documento embebido. Esto conserva la jerarquía sin necesidad de JOINs ni relaciones complejas.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Identificadores coincidentes:</b> el campo <i>_id</i> de MongoDB coincide con <i>Especie.IDProd</i> de la base de datos relacional MySQL, manteniendo la trazabilidad entre ambas bases.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Consulta jerárquica eficiente:</b> dado un identificador de especie, una sola operación <i>findOne</i> devuelve toda la documentación (principal y secundarios) organizada jerárquicamente.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>No requiere ORM:</b> se trabaja directamente con el driver nativo de MongoDB, cumpliendo la restricción técnica del proyecto.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(justificaciones)

elementos.append(Paragraph("3. Estructura del modelo documental", seccion_est))
elementos.append(Paragraph(
    "Cada documento en la colección <i>especies</i> tiene la siguiente estructura:", cuerpo_est))
estructura = Table(
    [
        ["Campo", "Tipo", "Descripción"],
        ["_id", "int", "Identificador de la especie, coincide con Especie.IDProd de MySQL"],
        ["documento_principal", "objeto", "Ficha de Especie con información esencial (nombre común, científico, categoría, cuidados, etc.)"],
        ["documentos_secundarios", "array de objetos", "Lista de documentos secundarios (Certificado Sanitario, Guía de Alimentación, Manual de Tratamiento, Historial de Crecimiento, Análisis de Agua)"],
    ],
    colWidths=[4*cm, 2.5*cm, 10*cm],
)
estructura.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef3f8")]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbbbbb")),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
]))
elementos.append(estructura)
elementos.append(Spacer(1, 8))

elementos.append(Paragraph("4. Archivos implementados", seccion_est))
archivos = Table(
    [
        ["Archivo", "Descripción"],
        ["mongo/01_modelo_y_datos.js", "Crea la colección <i>especies</i>, índices y carga 5 documentos de prueba (especies Neón Tetra, Guppy, Betta, Corydora Bronce, Pez Ángel), cada una con 5 documentos secundarios de tipos diferentes."],
        ["mongo/02_consulta_especie.js", "Dado el identificador de una especie (_id), devuelve su ficha principal y todos los documentos secundarios organizados jerárquicamente, ordenados alfabéticamente por tipo."],
    ],
    colWidths=[6*cm, 10*cm],
)
archivos.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef3f8")]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbbbbb")),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
]))
elementos.append(archivos)

elementos.append(Paragraph("5. Datos de prueba", seccion_est))
elementos.append(Paragraph(
    "Se insertaron 5 fichas de especie, cada una con 5 documentos secundarios (superando el mínimo requerido de 3):", cuerpo_est))
especies = Table(
    [
        ["#", "Especie", "Nombre Científico", "Categoría", "Documentos Secundarios"],
        ["1", "Neón Tetra", "Paracheirodon innesi", "Pez", "5 (todos los tipos)"],
        ["2", "Guppy", "Poecilia reticulata", "Pez", "5 (todos los tipos)"],
        ["3", "Betta", "Betta splendens", "Pez", "5 (todos los tipos)"],
        ["4", "Corydora Bronce", "Corydoras aeneus", "Pez", "5 (todos los tipos)"],
        ["5", "Pez Ángel", "Pterophyllum scalare", "Pez", "5 (todos los tipos)"],
    ],
    colWidths=[1*cm, 3*cm, 4*cm, 2.5*cm, 4.5*cm],
)
especies.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef3f8")]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbbbbb")),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
]))
elementos.append(especies)

elementos.append(Paragraph("6. Operación de consulta", seccion_est))
elementos.append(Paragraph(
    "La consulta (archivo <i>02_consulta_especie.js</i>) recibe el identificador de una especie y devuelve:", cuerpo_est))
consulta = ListFlowable(
    [
        ListItem(Paragraph("La ficha principal (documento_principal) con toda la información esencial de la especie.", bullet_est), value="circle"),
        ListItem(Paragraph("Todos los documentos secundarios organizados jerárquicamente y ordenados alfabéticamente por tipo.", bullet_est), value="circle"),
        ListItem(Paragraph("Un mensaje de error si la especie no existe.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(consulta)

elementos.append(Paragraph("7. Ejemplo de consulta", seccion_est))
elementos.append(Preformatted(
    "const especie = dbAquaLife.especies.findOne({ _id: especieId });\n"
    "\n"
    "if (!especie) {\n"
    "    printjson({\n"
    "        encontrado: false,\n"
    "        mensaje: `No existe la especie con identificador ${especieId}`\n"
    "    });\n"
    "    quit(1);\n"
    "}\n"
    "\n"
    "const secundarios = [...especie.documentos_secundarios].sort(\n"
    "    (a, b) => a.tipo.localeCompare(b.tipo)\n"
    ");\n"
    "\n"
    "printjson({\n"
    "    encontrado: true,\n"
    "    especie: {\n"
    "        id: especie._id,\n"
    "        documento_principal: especie.documento_principal,\n"
    "        documentos_secundarios: secundarios\n"
    "    },\n"
    "    total_documentos: secundarios.length\n"
    "});", style=codigo_est))

elementos.append(Paragraph("8. Decisiones de diseño y por qué no otras opciones", seccion_est))

decisiones = [
    ("Documentos embebidos en lugar de colección separada",
     "Se almacenan los documentos secundarios embebidos dentro del documento de la especie en lugar de una colección separada con referencias. Alternativa: colección separada <i>documentos_secundarios</i> con <i>especie_id</i> como referencia. Se rechazó porque requeriría una consulta adicional (lookup/join) para recuperar toda la documentación de una especie, y los documentos secundarios no tienen vida independiente de su especie."),
    ("Un único documento por especie en lugar de múltiples",
     "Cada especie es un único documento en MongoDB que contiene ficha principal y secundarios. Alternativa: un documento por ficha (uno principal y varios secundarios separados). Se rechazó porque fragmentaría la información y requeriría consultas múltiples para reconstruir la jerarquía completa."),
    ("MongoDB en lugar de MySQL para esta tarea",
     "La orientación permite usar otro modelo de datos visto en conferencias. Se eligió MongoDB por la naturaleza jerárquica y de estructura variable de los documentos. Alternativa: mantener todo en MySQL con tablas separadas. Se rechazó porque MySQL no maneja bien estructuras variables y requeriría múltiples tablas y JOINs complejos."),
    ("IDs coincidentes con MySQL (_id = Especie.IDProd)",
     "El campo _id de MongoDB se establece igual al IDProd de la tabla Especie en MySQL. Alternativa: generar IDs independientes en MongoDB. Se rechazó porque la orientación pide expresamente que los identificadores coincidan con los de la base de datos provista."),
]
for titulo, desc in decisiones:
    elementos.append(Paragraph(f"<b>{titulo}.</b> {desc}", cuerpo_est))

elementos.append(Paragraph("9. Limitaciones consideradas", seccion_est))
elementos.append(Paragraph(
    "• Los documentos secundarios se almacenan embebidos, lo que significa que no pueden compartirse entre múltiples especies. Esto es intencional: cada especie tiene su propia documentación específica.<br/>"
    "• Si un documento secundario necesita actualizarse para todas las especies, se debe actualizar en cada documento individualmente.<br/>"
    "• El índice único sobre <i>nombre_científico</i> asume que no hay especies con el mismo nombre científico en la base de datos.", cuerpo_est))

elementos.append(Spacer(1, 12))
elementos.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#999999"), spaceAfter=6))
elementos.append(Paragraph(
    "Generado automáticamente como parte del proceso de revisión del proyecto AquaLife. "
    "Este documento acompaña los archivos de la Pregunta 5 para commit.", estilos["Normal"]))

doc.build(elementos)
print("PDF generado: /home/lizzy/Escritorio/informes/consulta_5_explicacion.pdf")
