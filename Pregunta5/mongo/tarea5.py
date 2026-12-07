"""
Tarea 5: almacenamiento documental de fichas de especies en MongoDB.

Modelo:
- Una ficha principal embebida por especie en `fichas_especie`.
- Tres documentos secundarios embebidos: certificado sanitario, guia de
  alimentacion y manual de tratamiento.
- Documentos secundarios referenciados en `documentos_secundarios`: historial
  de crecimiento y analisis de agua.

La ficha principal conserva los datos relacionales relevantes y el identificador
IDProd se usa para relacionar ambas colecciones.
"""

import argparse
import random
from datetime import datetime, timezone
from typing import cast

import mysql.connector
from pymongo import ASCENDING, MongoClient

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "database": "AquaLife",
    "user": "root",
    "password": "root",
}

MONGO_URI = "mongodb://admin:password@127.0.0.1:27017/?authSource=admin"
DATABASE_NAME = "aqualife_docs"
FICHAS_COLLECTION = "fichas_especie"
SECUNDARIOS_COLLECTION = "documentos_secundarios"

ESPECIES_QUERY = """
SELECT
    e.IDProd,
    e.NombreCientifico,
    e.NombreComun,
    e.TipoSustrato,
    e.Categoria,
    e.HorasLuz,
    e.LitrosMinimosTanque,
    ta.Tipo AS TipoAgua,
    temp.Nombre AS Temporada,
    ce.Descripcion AS CuidadosEspecificos
FROM Especie AS e
JOIN TipoAgua AS ta ON ta.IDTA = e.IDTA
JOIN Temporada AS temp ON temp.IDT = e.IDT
JOIN Cuidados_Especificos AS ce ON ce.IDCE = e.IDCE
ORDER BY e.IDProd
LIMIT %s
"""


def utc_date(year: int, month: int, day: int) -> datetime:
    """Crea una fecha BSON UTC sin hora."""
    return datetime(year, month, day, tzinfo=timezone.utc)


def obtener_especies(limit: int) -> list[dict]:
    """Obtiene desde MySQL las especies que se convertiran en fichas."""
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(ESPECIES_QUERY, (limit,))
        filas = cast(list[dict], cursor.fetchall())
        cursor.close()
        return filas
    finally:
        conn.close()


def crear_indices(db) -> None:
    """Crea indices para consultas frecuentes por especie y tipo de documento."""
    db[FICHAS_COLLECTION].create_index(
        [("IDProd", ASCENDING)],
        unique=True,
        name="idx_ficha_id_prod",
    )
    db[SECUNDARIOS_COLLECTION].create_index(
        [("IDProd", ASCENDING), ("tipo", ASCENDING), ("fecha", ASCENDING)],
        name="idx_secundario_especie_tipo_fecha",
    )


def generar_ficha(especie: dict, seed: int) -> dict:
    """Genera la ficha principal y sus tres documentos secundarios embebidos."""
    rng = random.Random(seed)
    id_prod = especie["IDProd"]

    ph_min = round(rng.uniform(6.0, 7.0), 1)
    ph_max = round(rng.uniform(max(7.1, ph_min + 0.2), 8.0), 1)
    temperatura_min = rng.randint(20, 25)
    temperatura_max = rng.randint(26, 30)

    resultado_sanitario = rng.choice(["Apto", "No Apto"])
    semanas_cuarentena = rng.randint(1, 4)

    enfermedad = rng.choice(
        [
            {
                "nombre": "Ich",
                "agente": "Ichthyophthirius multifiliis",
                "sintomas": ["Puntos blancos", "Rascado contra el sustrato"],
            },
            {
                "nombre": "Podredumbre del rizoma",
                "agente": "Bacteria o hongos acuaticos",
                "sintomas": ["Rizoma blando", "Hojas amarillas"],
            },
            {
                "nombre": "Blanqueamiento",
                "agente": "Perdida de zooxantelas",
                "sintomas": ["Tejido aclarado", "Perdida de color"],
            },
        ]
    )

    return {
        "IDProd": id_prod,
        "nombreCientifico": especie["NombreCientifico"].strip(),
        "nombreComun": especie["NombreComun"].strip(),
        "categoria": especie["Categoria"].strip(),
        "tipoAgua": especie["TipoAgua"].strip(),
        "temporada": especie["Temporada"].strip(),
        "cuidadosEspecificos": especie["CuidadosEspecificos"].strip(),
        "tipoSustrato": especie["TipoSustrato"].strip(),
        "horasLuz": especie["HorasLuz"],
        "litrosMinimosTanque": especie["LitrosMinimosTanque"],
        "parametrosAgua": {
            "pHMin": ph_min,
            "pHMax": ph_max,
            "temperaturaMinC": temperatura_min,
            "temperaturaMaxC": temperatura_max,
        },
        "tamanoMaximoCm": rng.randint(5, 40),
        "esperanzaVidaAnios": rng.randint(2, 15),
        "nivelCuidado": rng.choice(["Facil", "Medio", "Dificil", "Muy Dificil"]),
        "dieta": rng.choice(
            [
                "Omnivoro",
                "Herbivoro",
                "Carnivoro",
                "Fotosintetico y planctivoro",
            ]
        ),
        "schemaVersion": 1,
        "actualizadoEn": utc_date(2026, 12, 6),
        "fuenteRelacional": {
            "tabla": "Especie",
            "IDProd": id_prod,
        },
        "documentosSecundarios": [
            {
                "tipo": "Certificado Sanitario",
                "numeroCertificado": f"CERT-2026-{id_prod:04d}",
                "emitidoPor": "Clinica Veterinaria Acuatica Habana",
                "fechaEmision": utc_date(2026, 1, 10),
                "fechaVencimiento": utc_date(2027, 1, 10),
                "resultado": resultado_sanitario,
                "observaciones": (
                    f"Cuarentena completada durante {semanas_cuarentena} semanas. "
                    "No se observaron problemas sanitarios relevantes."
                    if resultado_sanitario == "Apto"
                    else f"Se requiere seguimiento durante {semanas_cuarentena} semanas."
                ),
            },
            {
                "tipo": "Guia de Alimentacion Estacional",
                "temporada": especie["Temporada"].strip(),
                "alimentos": rng.sample(
                    [
                        "Escamas finas",
                        "Artemia",
                        "Dafnia",
                        "Alimento vegetal",
                        "Zooplancton",
                    ],
                    k=2,
                ),
                "frecuenciaDiaria": rng.randint(1, 5),
                "notas": "Administrar raciones pequenas y retirar el excedente.",
            },
            {
                "tipo": "Manual de Tratamiento de Enfermedades",
                "enfermedades": [
                    {
                        "nombre": enfermedad["nombre"],
                        "agente": enfermedad["agente"],
                        "sintomas": enfermedad["sintomas"],
                        "tratamiento": "Aplicar el tratamiento indicado por un especialista acuatico.",
                        "prevencion": "Mantener parametros estables y realizar cambios parciales de agua.",
                    }
                ],
            },
        ],
    }


def generar_documentos_referenciados(especie: dict, seed: int) -> list[dict]:
    """Genera al menos tres documentos secundarios referenciados por especie."""
    rng = random.Random(seed)
    id_prod = especie["IDProd"]

    documentos = []
    for etapa in ["juvenil", "adulto", "anciano"]:
        documento = {
            "IDProd": id_prod,
            "tipo": "Historial de Crecimiento",
            "fecha": utc_date(
                rng.randint(2025, 2026), rng.randint(1, 12), rng.randint(1, 28)
            ),
            "etapa": etapa,
            "tamanoCm": rng.randint(2, 35),
        }
        documentos.append(documento)

        analisis = {
            "IDProd": id_prod,
            "tipo": "Analisis de Agua",
            "fecha": utc_date(
                rng.randint(2025, 2026), rng.randint(1, 12), rng.randint(1, 28)
            ),
            "etapa": etapa,
            "pH": round(rng.uniform(6.0, 8.0), 1),
            "temperaturaC": rng.randint(20, 30),
        }
        documentos.append(analisis)

    return documentos


def cargar_mongo(limit: int = 5) -> dict:
    """Reemplaza los datos de prueba y devuelve el resumen de la carga."""
    especies = obtener_especies(limit)
    if not especies:
        raise RuntimeError("No se encontraron especies en MySQL")

    cliente = MongoClient(MONGO_URI)
    try:
        db = cliente[DATABASE_NAME]
        crear_indices(db)

        fichas = db[FICHAS_COLLECTION]
        secundarios = db[SECUNDARIOS_COLLECTION]

        fichas.delete_many({})
        secundarios.delete_many({})

        fichas_insertadas = []
        documentos_insertados = []

        for offset, especie in enumerate(especies, start=1):
            seed = 2026 * 1000 + especie["IDProd"]
            fichas_insertadas.append(generar_ficha(especie, seed))
            documentos_insertados.extend(
                generar_documentos_referenciados(especie, seed + offset)
            )

        result_fichas = fichas.insert_many(fichas_insertadas)
        result_secundarios = secundarios.insert_many(documentos_insertados)

        return {
            "fichas": len(result_fichas.inserted_ids),
            "documentos_secundarios": len(result_secundarios.inserted_ids),
        }
    finally:
        cliente.close()


def obtener_documentos_especie(id_prod: int) -> dict | None:
    """
    Devuelve una ficha principal con sus documentos secundarios organizados.

    Los documentos embebidos vienen dentro de la ficha. Los referenciados se
    buscan en la segunda coleccion mediante IDProd y se combinan con los
    embebidos en una lista jerarquica ordenada por tipo y fecha.
    """
    cliente = MongoClient(MONGO_URI)
    try:
        db = cliente[DATABASE_NAME]
        ficha = db[FICHAS_COLLECTION].find_one({"IDProd": id_prod})
        if ficha is None:
            return None

        secundarios = []
        for documento in ficha.get("documentosSecundarios", []):
            copia = dict(documento)
            copia["almacenamiento"] = "embebido"
            secundarios.append(copia)

        referenciados = (
            db[SECUNDARIOS_COLLECTION]
            .find({"IDProd": id_prod})
            .sort([("tipo", ASCENDING), ("fecha", ASCENDING)])
        )

        for documento in referenciados:
            copia = dict(documento)
            copia.pop("_id", None)
            copia["almacenamiento"] = "referenciado"
            secundarios.append(copia)

        secundarios.sort(
            key=lambda documento: (
                str(documento.get("tipo", "")),
                str(documento.get("fecha", "")),
            )
        )

        resultado = dict(ficha)
        resultado.pop("_id", None)
        resultado["documentosSecundarios"] = secundarios
        resultado["totalDocumentosSecundarios"] = len(secundarios)

        resumen = {}
        for documento in secundarios:
            tipo = documento["tipo"]
            resumen[tipo] = resumen.get(tipo, 0) + 1
        resultado["resumenSecundarios"] = resumen
        return resultado
    finally:
        cliente.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Carga fichas de especies en MongoDB")
    parser.add_argument(
        "--limit", type=int, default=5, help="Numero de fichas a cargar"
    )
    parser.add_argument("--consulta", type=int, help="IDProd de una ficha a consultar")
    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit debe ser al menos 1")

    resumen = cargar_mongo(args.limit)
    print(
        f"Carga completada: {resumen['fichas']} fichas y "
        f"{resumen['documentos_secundarios']} documentos secundarios"
    )

    id_consulta = args.consulta
    if id_consulta is not None:
        resultado = obtener_documentos_especie(id_consulta)
        print(resultado)


if __name__ == "__main__":
    main()
