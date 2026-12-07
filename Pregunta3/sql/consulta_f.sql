-- ============================================================
-- Ejercicio 3, inciso f
-- Trigger de auditoría de precios
-- ============================================================
--
-- Implementa un disparador que se active automáticamente cuando se
-- modifique el precio de un producto en la tabla Producto.
--
-- Requisitos cumplidos:
--   1) Crear la tabla de auditoría Historial_Precios con la estructura
--      apropiada para almacenar los cambios de precio.
--   2) Registrar: producto afectado, precio anterior, precio nuevo,
--      fecha, hora y usuario que realiza el cambio.
--   3) Calcular el porcentaje de cambio en el precio.
--   4) El trigger se activa solo cuando el precio realmente cambia.
--
-- Diseno:
--   - Tabla Historial_Precios con clave primaria autonumerica y
--     foreign key a Producto(IDProd).
--   - Trigger AFTER UPDATE ON Producto (se ejecuta despues de que
--     MySQL confirme la actualizacion, por lo que NEW.Precio ya es
--     el valor persistido).
--   - Se usa OLD.Precio <> NEW.Precio para evitar registrar cambios
--     nulos (por ejemplo, actualizar otros campos sin tocar el precio).
--   - El porcentaje de cambio se calcula dentro del trigger y se
--     almacena ya redondeado a 2 decimales.
--   - El usuario que realiza el cambio se obtiene con CURRENT_USER()
--     de MySQL (usuario de la sesion conectada).
-- ============================================================

USE AquaLife;

-- ------------------------------------------------------------------
-- Tabla de auditoría: Historial de cambios de precio de productos
-- ------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Historial_Precios (
    IDHistorial INT NOT NULL AUTO_INCREMENT,
    IDProd INT NOT NULL,
    PrecioAnterior FLOAT NOT NULL,
    PrecioNuevo FLOAT NOT NULL,
    PorcentajeCambio FLOAT NOT NULL,
    FechaCambio DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UsuarioCambio VARCHAR(100) NOT NULL,
    PRIMARY KEY (IDHistorial),
    FOREIGN KEY fk_historial_producto (IDProd)
        REFERENCES Producto(IDProd)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------------
-- Trigger: se dispara tras actualizar un producto y registra el cambio
-- de precio solo si el precio realmente vario.
-- ------------------------------------------------------------------

DELIMITER //

DROP TRIGGER IF EXISTS trg_auditoria_precios //

CREATE TRIGGER trg_auditoria_precios
AFTER UPDATE ON Producto
FOR EACH ROW
BEGIN
    IF OLD.Precio <> NEW.Precio THEN
        INSERT INTO Historial_Precios (
            IDProd,
            PrecioAnterior,
            PrecioNuevo,
            PorcentajeCambio,
            UsuarioCambio
        ) VALUES (
            OLD.IDProd,
            OLD.Precio,
            NEW.Precio,
            ROUND(((NEW.Precio - OLD.Precio) / OLD.Precio) * 100, 2),
            CURRENT_USER()
        );
    END IF;
END//

DELIMITER ;

-- ------------------------------------------------------------------
-- Ejemplo de consulta para revisar el historial de un producto:
--   SELECT * FROM Historial_Precios WHERE IDProd = <id_producto>
--   ORDER BY FechaCambio DESC;
-- ------------------------------------------------------------------
