"""Profile and inclusive-date activity analysis."""

from datetime import date
from app.db.mysql_client import MySQLClient


def validate_id(idu: int) -> int:
    if isinstance(idu, bool) or not isinstance(idu, int) or idu < 1:
        raise ValueError("El IDU debe ser un entero positivo.")
    return idu


def validate_dates(start: date, end: date) -> None:
    if start > end:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")


def get_profile_and_activity(
    client: MySQLClient, idu: int, start: date, end: date
) -> tuple[dict, list[dict]]:
    idu = validate_id(idu)
    validate_dates(start, end)

    profiles = client.fetch_all(
        """
        SELECT u.IDU, u.Nombre, u.Email, u.DireccionParticular,
               u.FechaDeNacimiento,
               (SELECT COUNT(*) FROM Compra c
                WHERE c.IDUC = u.IDU) AS Compras,
               (SELECT COUNT(*) FROM Compra c
                WHERE c.IDUV = u.IDU) AS Ventas
        FROM Usuario u
        WHERE u.IDU = %s
        """,
        (idu,),
    )
    if not profiles:
        raise LookupError("No existe un usuario con ese IDU.")

    rows = client.fetch_all(
        "CALL sp_analisis_usuario(%s, %s, %s)", (idu, start, end)
    )
    return profiles[0], rows
