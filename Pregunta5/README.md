# Pregunta 5: documentación jerárquica de especies

La solución usa MongoDB por su modelo documental. Cada especie se representa como
un documento único que contiene una ficha principal y una colección ordenada de
documentos secundarios relacionados.

## Archivos

1. `mongo/01_modelo_y_datos.js`: crea la colección `especies`, su índice único
   y cinco documentos de prueba.
2. `mongo/02_consulta_especie.js`: recibe el identificador de una especie y
   devuelve su ficha principal y todos sus documentos secundarios.

## Diseño documental

El campo `_id` coincide con `Especie.IDProd` de MySQL. De este modo se conserva
la trazabilidad con la base relacional:

```text
Especie
├── documento_principal
│   └── Ficha de Especie
└── documentos_secundarios
    ├── Certificado Sanitario
    ├── Guía de Alimentación Estacional
    ├── Manual de Tratamiento de Enfermedades
    ├── Historial de Crecimiento
    └── Análisis de Agua
```

Los documentos secundarios se almacenan embebidos porque pertenecen al ciclo de
vida de una especie, se consultan casi siempre junto con su ficha y no requieren
compartirse ni relacionarse con varias especies. Esta estructura evita consultas
entre documentos y conserva la jerarquía de forma natural.

## Ejecución

Iniciar MongoDB:

```bash
docker compose up -d mongo
```

Crear el modelo y cargar los datos de prueba:

```bash
docker exec -i aqualife_mongo mongosh \
  --username admin --password password --authenticationDatabase admin \
  < Pregunta5/mongo/01_modelo_y_datos.js
```

Consultar la especie con `_id = 1`:

```bash
docker exec -i aqualife_mongo mongosh \
  --username admin --password password --authenticationDatabase admin \
  < Pregunta5/mongo/02_consulta_especie.js
```

Para consultar otra especie, cambie `ESPECIE_ID` al inicio de
`02_consulta_especie.js` y vuelva a ejecutar el script. También puede consultar
directamente desde la línea de comandos (ejemplo para `_id = 5`):

```bash
docker exec -i aqualife_mongo mongosh \
  --username admin --password password --authenticationDatabase admin \
  --eval 'const d = db.getSiblingDB("AquaLifeDocs"); printjson(d.especies.findOne({_id: 5}))'
```

## Justificación

- Los datos principales y secundarios varían juntos, por lo que embebidos forman
  una unidad documental adecuada.
- MongoDB permite representar documentos secundarios con campos propios sin
  imponer la misma estructura a todas las especies.
- Consultar por `_id` debe devolver una sola lectura y organizar la respuesta
  jerárquicamente.
- La duplicación se evita dentro de una especie: cada documento secundario existe
  una sola vez embebido en su ficha principal.
