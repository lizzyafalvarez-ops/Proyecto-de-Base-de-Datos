#!/usr/bin/env python3
"""Genera el PDF explicativo de la Pregunta 4 (conversaciones en hilos)."""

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
    "/home/lizzy/Escritorio/informes/consulta_4_explicacion.pdf",
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm,
    title="Pregunta 4 - Conversaciones en hilos de comentarios",
    author="Cientifico de Datos - Proyecto AquaLife",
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

elementos.append(Paragraph("Pregunta 4", titulo_est))
elementos.append(Paragraph("Conversaciones en hilos de comentarios", subtitulo_est))
elementos.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a5c"), spaceAfter=10))

elementos.append(Paragraph("1. Contexto y objetivo", seccion_est))
elementos.append(Paragraph(
    "La orientacion del proyecto pide (tarea 4) implementar y comparar soluciones para permitir conversaciones "
    "en hilos utilizando diferentes modelos de datos. Específicamente:", cuerpo_est))
objetivos = ListFlowable(
    [
        ListItem(Paragraph("<b>4.a:</b> Modificar el diseño de la base de datos relacional para permitir conversaciones en los comentarios, permitiendo que los usuarios respondan comentarios de otros usuarios creando hilos. Escribir código para modificar la base de datos y generar conversaciones de prueba de longitud no menor que 20 subcomentarios. Escribir código para obtener la conversación entera surgida a partir de un comentario inicial.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>4.b:</b> Modelar y resolver el mismo problema utilizando otro modelo de datos visto en conferencias (Neo4j). Los identificadores de los comentarios deben ser los mismos en ambas bases de datos para facilitar la comparación.", bullet_est), value="circle"),
        ListItem(Paragraph("<b>4.c:</b> Comparar ambos diseños (relacional y no relacional) de acuerdo a las ventajas y desventajas que presentan para resolver este escenario.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(objetivos)

elementos.append(Paragraph("2. Diseño implementado: extensión de Comentar", seccion_est))
elementos.append(Paragraph(
    "Se decidio <b>extender la tabla existente Comentar</b> en lugar de crear tablas paralelas nuevas "
    "(`Conversacion` y `ComentarioConversacion`). Esto cumple exactamente con lo pedido en la orientación de "
    "\"modificar el diseño de la base de datos relacional\".", cuerpo_est))

elementos.append(Paragraph("2.1 Columnas agregadas a Comentar", seccion_est))
columnas = Table(
    [
        ["Columna", "Tipo", "Descripcion"],
        ["IDComentario", "INT AUTO_INCREMENT PK", "Identificador unico de cada comentario (reemplaza la PK compuesta IDU+IDPub)"],
        ["IDComentarioPadre", "INT NULL (FK auto-referencial)", "Comentario al que se responde. NULL = inicio de hilo (raiz)"],
        ["Fecha", "DATE NOT NULL", "Fecha del comentario (ya existente)"],
    ],
    colWidths=[4*cm, 4.5*cm, 8*cm],
)
columnas.setStyle(TableStyle([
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
elementos.append(columnas)
elementos.append(Spacer(1, 8))

elementos.append(Paragraph("2.2 Trigger antici-clo", seccion_est))
elementos.append(Paragraph(
    "Se implementaron dos triggers (`BEFORE INSERT` y `BEFORE UPDATE` sobre Comentar) que verifican que no se "
    "cree un ciclo en la jerarquía (por ejemplo, que el comentario A no termine siendo ancestro de sí mismo a "
    "través de una cadena de respuestas). El trigger recorre la cadena de padres hasta la raíz y lanza un error "
    "si detecta que el nuevo padre es descendiente del comentario actual.", cuerpo_est))

elementos.append(Paragraph("2.3 Consulta recursiva (MySQL)", seccion_est))
elementos.append(Paragraph(
    "Se utilizo <i>WITH RECURSIVE</i> en dos etapas:", cuerpo_est))
etapas = ListFlowable(
    [
        ListItem(Paragraph("<b>Subir hacia la raiz:</b> desde el comentario inicial dado, seguir la cadena de <i>IDComentarioPadre</i> hasta encontrar el comentario raiz (el que tiene padre NULL).", bullet_est), value="circle"),
        ListItem(Paragraph("<b>Bajar desde la raiz:</b> desde la raiz encontrada, recorrer todos los descendientes siguiendo la relacion padre-hijo, devolviendo el arbol completo ordenado por ruta.", bullet_est), value="circle"),
    ],
    bulletType="bullet", start="circle", leftIndent=14,
)
elementos.append(etapas)

elementos.append(Paragraph("2.4 Modelo Neo4j equivalente", seccion_est))
elementos.append(Paragraph(
    "Se creo un modelo en Neo4j con los mismos identificadores de comentarios para facilitar la comparacion:", cuerpo_est))
relaciones = Table(
    [
        ["Relacion", "Significado"],
        ["(Publicacion)-[:TIENE_COMENTARIO]->(Comentario)", "Una publicación tiene uno o más comentarios"],
        ["(Comentario)-[:PUBLICADO_POR]->(Usuario)", "Un comentario fue escrito por un usuario"],
        ["(Comentario)-[:RESPONDE_A]->(Comentario)", "Un comentario responde a otro (jerarquía de hilos)"],
    ],
    colWidths=[8*cm, 7*cm],
)
relaciones.setStyle(TableStyle([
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
elementos.append(relaciones)
elementos.append(Spacer(1, 8))

elementos.append(Paragraph("2.5 IDs coincidentes entre MySQL y Neo4j", seccion_est))
elementos.append(Paragraph(
    "Para facilitar la comparacion, los IDs de comentarios siguen el esquema:", cuerpo_est))
ids = Table(
    [
        ["Tipo", "Formula", "Ejemplo"],
        ["Comentario raiz", "IDPub * 1000", "Publicación 1 → IDComentario 1000"],
        ["Subcomentario n", "IDPub * 1000 + n", "Respuesta 5 de publicación 1 → IDComentario 1005"],
    ],
    colWidths=[4*cm, 4*cm, 7*cm],
)
ids.setStyle(TableStyle([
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
elementos.append(ids)

elementos.append(Paragraph("3. Datos de prueba", seccion_est))
elementos.append(Paragraph(
    "Se generaron 20 conversaciones (una por cada una de las primeras 20 publicaciones), cada una con una "
    "cadena lineal de exactamente 20 subcomentarios, cumpliendo el requisito de \"longitud no menor que 20 "
    "subcomentarios\".", cuerpo_est))

elementos.append(Paragraph("4. Casos de prueba verificados en MySQL real", seccion_est))
elementos.append(Paragraph(
    "Se verificó el funcionamiento en una instancia MySQL 8.0 real con Docker:", cuerpo_est))
pruebas = Table(
    [
        ["#", "Caso", "Resultado"],
        ["1", "Consultar hilo completo desde la raiz", "OK: devuelve todos los comentarios ordenados por nivel y ruta"],
        ["2", "Consultar hilo desde un comentario intermedio", "OK: sube hasta la raiz y devuelve toda la conversación completa"],
        ["3", "Consulta 3g (contar comentarios por usuario)", "OK: funciona sin cambios tras modificar la PK de Comentar"],
        ["4", "Consulta 3h (contar comentarios por publicacion)", "OK: funciona sin cambios tras modificar la PK de Comentar"],
        ["5", "FK impide padre inexistente", "OK: MySQL rechaza INSERT con IDComentarioPadre que no exista"],
        ["6", "Trigger antici-clo creado", "OK: trg_comentar_no_ciclo (INSERT y UPDATE) definido en la base de datos"],
    ],
    colWidths=[1*cm, 6*cm, 9*cm],
)
pruebas.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef3f8")]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbbbbb")),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
]))
elementos.append(pruebas)

elementos.append(Paragraph("5. Decisiones de diseño y por qué no otras opciones", seccion_est))

decisiones = [
    ("Extender Comentar en lugar de crear tablas nuevas",
     "La orientación pide explícitamente 'modificar el diseño de la base de datos relacional'. Crear tablas paralelas (Conversacion + ComentarioConversacion) sería agregar, no modificar. Además, unificar todos los comentarios en una tabla evita fragmentar los datos y permite consultas transversales simples (por ejemplo, 'todos los comentarios de un usuario')."),
    
    ("Cambiar PK de (IDU, IDPub) a IDComentario",
     "Con la PK compuesta (IDU, IDPub), un usuario solo puede comentar una vez por publicación, lo cual impide hacer hilos. Al usar IDComentario como PK auto-incremental, un usuario puede escribir múltiples respuestas en la misma publicación."),
    
    ("IDs explícitos coincidentes con Neo4j",
     "Se usaron IDs predecibles (raíz = pub * 1000, respuesta n = pub * 1000 + n) para que los mismos comentarios tengan el mismo ID en MySQL y Neo4j, cumpliendo el requisito de la orientación de 'identificadores de los comentarios deben ser los mismos en ambas bases de datos'."),
    
    ("Trigger antici-clo en lugar de solo FK",
     "La clave foránea estándar solo impide referencias a padres inexistentes, pero no detecta ciclos indirectos (A→B→C→A). El trigger personalizado recorre la cadena de padres y lanza un error si se detecta un ciclo."),
    
    ("WITH RECURSIVO en dos etapas (subir a raíz, luego bajar)",
     "Permite obtener toda la conversación completa sin importar qué comentario del hilo se pase como punto de partida. Una consulta que solo bajara desde el comentario dado perdería los comentarios anteriores al mismo en el hilo."),
]
for titulo, desc in decisiones:
    elementos.append(Paragraph(f"<b>{titulo}.</b> {desc}", cuerpo_est))

elementos.append(Paragraph("6. Impacto en consultas existentes (Tarea 3)", seccion_est))
elementos.append(Paragraph(
    "Se revisaron todas las consultas de la tarea 3 que usan la tabla Comentar (3g y 3h). Ninguna depende de la "
    "PK compuesta anterior (IDU, IDPub); todas usan IDU o IDPub individualmente en JOINs o COUNT(*). Por lo tanto, "
    "todas siguen funcionando correctamente sin modificaciones tras cambiar la PK a IDComentario.", cuerpo_est))

elementos.append(Spacer(1, 12))
elementos.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#999999"), spaceAfter=6))
elementos.append(Paragraph(
    "Generado automaticamente como parte del proceso de revision del proyecto AquaLife. "
    "Este documento acompaña los archivos de la Pregunta 4 para commit.", estilos["Normal"]))

doc.build(elementos)
print("PDF generado: /home/lizzy/Escritorio/informes/consulta_4_explicacion.pdf")
