"""Validated, read-only allowlist for assignment SQL queries."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AllowlistQuery:
    key: str
    title: str
    sql: str


PREGUNTA3_DIR = Path(__file__).resolve().parents[3] / "Pregunta3"


def _read_sql(filename: str) -> str:
    path = PREGUNTA3_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"No se encontró {path}")
    sql = path.read_text(encoding="utf-8")
    # Remove USE AquaLife; the connection already targets the database.
    lines = [line for line in sql.splitlines() if not line.strip().upper().startswith("USE ")]
    return "\n".join(lines)


QUERIES = (
    AllowlistQuery(
        "consulta_a.sql",
        "3.a — Termómetro de la comunidad",
        _read_sql("consulta_a.sql"),
    ),
    AllowlistQuery(
        "consulta_b.sql",
        "3.b — Publicaciones mejor recibidas",
        _read_sql("consulta_b.sql"),
    ),
    AllowlistQuery(
        "consulta_c.sql",
        "3.c — Perfil demográfico (edades)",
        _read_sql("consulta_c.sql"),
    ),
    AllowlistQuery(
        "consulta_d.sql",
        "3.d — Tendencias por tipo de agua",
        _read_sql("consulta_d.sql"),
    ),
    AllowlistQuery(
        "consulta_e.sql",
        "3.e — Vendedores mejor calificados",
        _read_sql("consulta_e.sql"),
    ),
    AllowlistQuery(
        "consulta_i.sql",
        "3.i — Patrones anómalos en vendedores",
        _read_sql("consulta_i.sql"),
    ),
)


def get_allowlisted_query(key: str) -> AllowlistQuery:
    for query in QUERIES:
        if query.key == key:
            return query
    raise ValueError("Consulta no permitida.")
