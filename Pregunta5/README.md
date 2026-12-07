# Pregunta 5

Almacenamiento documental de fichas de especies en MongoDB.

## Organización

- `mongo/`: script que extrae especies de MySQL y crea documentos en MongoDB.

La carga combina documentos embebidos dentro de la ficha principal con documentos secundarios referenciados por `IDProd`.
