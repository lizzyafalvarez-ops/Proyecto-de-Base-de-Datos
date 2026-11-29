"""Safe product price operations and audit review."""

from decimal import Decimal, InvalidOperation
from app.db.mysql_client import MySQLClient


def validate_price(value: float | str | Decimal) -> Decimal:
    try:
        price = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("El precio no es válido.")
    if not price.is_finite() or price < Decimal("0.01") or price > Decimal("1000000"):
        raise ValueError("El precio debe estar entre 0.01 y 1000000.")
    return price.quantize(Decimal("0.01"))


def list_products(client: MySQLClient) -> list[dict]:
    return client.fetch_all(
        "SELECT IDProd, Nombre, Descripcion, Precio FROM Producto ORDER BY IDProd"
    )


def get_audit(client: MySQLClient, product_id: int | None = None) -> list[dict]:
    if product_id is None:
        return client.fetch_all(
            """
            SELECT IDAuditoria, IDProd, PrecioAnterior, PrecioNuevo,
                   FechaEvento, UsuarioDB
            FROM Pregunta6_AuditoriaProducto
            ORDER BY FechaEvento DESC, IDAuditoria DESC
            LIMIT 100
            """
        )
    return client.fetch_all(
        """
        SELECT IDAuditoria, IDProd, PrecioAnterior, PrecioNuevo,
               FechaEvento, UsuarioDB
        FROM Pregunta6_AuditoriaProducto
        WHERE IDProd = %s
        ORDER BY FechaEvento DESC, IDAuditoria DESC
        """,
        (product_id,),
    )


def update_price(
    client: MySQLClient, product_id: int, new_price: float | str | Decimal
) -> dict:
    if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id < 1:
        raise ValueError("El ID de producto debe ser positivo.")
    price = validate_price(new_price)

    with client.connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT IDProd, Nombre, Precio FROM Producto WHERE IDProd = %s",
                (product_id,),
            )
            product = cursor.fetchone()
            if not product:
                raise LookupError("El producto no existe.")
            if Decimal(str(product["Precio"])) == price:
                raise ValueError("El precio nuevo debe ser distinto al actual.")

            cursor.execute(
                "UPDATE Producto SET Precio = %s WHERE IDProd = %s",
                (float(price), product_id),
            )
            cursor.execute(
                """
                SELECT IDAuditoria, IDProd, PrecioAnterior, PrecioNuevo,
                       FechaEvento, UsuarioDB
                FROM Pregunta6_AuditoriaProducto
                WHERE IDProd = %s
                ORDER BY FechaEvento DESC, IDAuditoria DESC
                LIMIT 1
                """,
                (product_id,),
            )
            audit = cursor.fetchone()
            if not audit:
                raise RuntimeError("No se encontró la auditoría producida por el trigger.")
            connection.commit()
            return {
                "IDProd": product_id,
                "Nombre": product["Nombre"],
                "PrecioNuevo": price,
                "Auditoria": audit,
            }
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
