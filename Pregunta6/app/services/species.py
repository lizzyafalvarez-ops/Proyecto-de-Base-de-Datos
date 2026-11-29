"""MongoDB species filtering and document display."""

import re


def build_species_filter(
    text: str = "",
    category: str = "",
    water: str = "",
) -> dict:
    principal: dict = {}
    if text:
        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9 ._-]{1,100}", text):
            raise ValueError("El texto de búsqueda contiene caracteres no válidos.")
        escaped = re.escape(text)
        principal["$or"] = [
            {"documento_principal.nombre_comun": {"$regex": escaped, "$options": "i"}},
            {"documento_principal.nombre_cientifico": {"$regex": escaped, "$options": "i"}},
        ]
    if category:
        principal["documento_principal.categoria"] = category
    if water:
        principal["documento_principal.tipo_agua"] = water
    return principal
