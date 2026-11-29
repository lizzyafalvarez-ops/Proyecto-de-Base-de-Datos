-- AquaLife Pregunta 6 - objetos de configuración manual.
-- Revisar y ejecutar este archivo explícitamente; la aplicación no lo ejecuta.

USE AquaLife;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_analisis_usuario//

CREATE PROCEDURE sp_analisis_usuario(
    IN p_IDU INT,
    IN p_FechaInicio DATE,
    IN p_FechaFin DATE
)
BEGIN
    SELECT 'Reaccionar' AS TipoActividad,
           r.Fecha AS Fecha,
           r.IDPub AS Referencia
    FROM Reaccionar r
    WHERE r.IDU = p_IDU
      AND r.Fecha BETWEEN p_FechaInicio AND p_FechaFin

    UNION ALL

    SELECT 'Compra_comprador' AS TipoActividad,
           c.Fecha AS Fecha,
           c.IDProd AS Referencia
    FROM Compra c
    WHERE c.IDUC = p_IDU
      AND c.Fecha BETWEEN p_FechaInicio AND p_FechaFin

    UNION ALL

    SELECT 'Compra_vendedor' AS TipoActividad,
           c.Fecha AS Fecha,
           c.IDProd AS Referencia
    FROM Compra c
    WHERE c.IDUV = p_IDU
      AND c.Fecha BETWEEN p_FechaInicio AND p_FechaFin

    UNION ALL

    SELECT 'Contribucion' AS TipoActividad,
           cb.Fecha AS Fecha,
           cb.IDProd AS Referencia
    FROM Contribucion cb
    WHERE cb.IDU = p_IDU
      AND cb.Fecha BETWEEN p_FechaInicio AND p_FechaFin

    UNION ALL

    SELECT 'ComentarioConversacion' AS TipoActividad,
           CAST(cc.Fecha AS DATE) AS Fecha,
           cc.IDComentario AS Referencia
    FROM ComentarioConversacion cc
    WHERE cc.IDU = p_IDU
      AND cc.Fecha >= p_FechaInicio
      AND cc.Fecha < DATE_ADD(p_FechaFin, INTERVAL 1 DAY);
END//

CREATE TABLE IF NOT EXISTS Pregunta6_AuditoriaProducto (
    IDAuditoria INT NOT NULL AUTO_INCREMENT,
    IDProd INT NOT NULL,
    PrecioAnterior DECIMAL(12,2) NOT NULL,
    PrecioNuevo DECIMAL(12,2) NOT NULL,
    FechaEvento DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UsuarioDB VARCHAR(255) NOT NULL,
    PRIMARY KEY (IDAuditoria),
    INDEX idx_p6_producto (IDProd),
    CONSTRAINT fk_p6_aud_producto
        FOREIGN KEY (IDProd) REFERENCES Producto(IDProd)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

DROP TRIGGER IF EXISTS Pregunta6_producto_precio_au//

CREATE TRIGGER Pregunta6_producto_precio_au
AFTER UPDATE ON Producto
FOR EACH ROW
BEGIN
    IF OLD.Precio <> NEW.Precio THEN
        INSERT INTO Pregunta6_AuditoriaProducto
            (IDProd, PrecioAnterior, PrecioNuevo, FechaEvento, UsuarioDB)
        VALUES
            (NEW.IDProd, OLD.Precio, NEW.Precio, CURRENT_TIMESTAMP, CURRENT_USER());
    END IF;
END//

DELIMITER ;
