USE AquaLife;

SET @publicacion_fecha_existe = (
  SELECT COUNT(*)
  FROM information_schema.columns
  WHERE table_schema = DATABASE()
    AND table_name = 'Publicacion'
    AND column_name = 'Fecha'
);
SET @sql = IF(
  @publicacion_fecha_existe = 0,
  'ALTER TABLE Publicacion ADD COLUMN Fecha DATE NOT NULL DEFAULT ''2026-01-01''',
  'SELECT 1'
);
PREPARE agregar_fecha_publicacion FROM @sql;
EXECUTE agregar_fecha_publicacion;
DEALLOCATE PREPARE agregar_fecha_publicacion;

CREATE TABLE IF NOT EXISTS Pregunta6_AuditoriaProducto (
  IDAuditoria INT NOT NULL AUTO_INCREMENT,
    IDProd INT NOT NULL,
    PrecioAnterior FLOAT NOT NULL,
    PrecioNuevo FLOAT NOT NULL,
  FechaEvento DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UsuarioDB VARCHAR(100) NOT NULL,
  PRIMARY KEY (IDAuditoria),
  FOREIGN KEY fk_pregunta6_auditoria_producto (IDProd)
        REFERENCES Producto(IDProd)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

DELIMITER //

DROP PROCEDURE IF EXISTS sp_analisis_usuario //

CREATE PROCEDURE sp_analisis_usuario(
    IN p_id_usuario INT,
    IN p_fecha_inicio DATE,
    IN p_fecha_fin DATE
)
BEGIN
    IF p_fecha_inicio IS NULL OR p_fecha_fin IS NULL
       OR p_fecha_inicio > p_fecha_fin THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El intervalo de fechas no es valido';
    END IF;

    SELECT
        p_id_usuario AS IDUsuario,
        p_fecha_inicio AS FechaInicio,
        p_fecha_fin AS FechaFin,
        (SELECT COUNT(*) FROM Publicacion
         WHERE IDU = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS TotalPublicaciones,
        (SELECT COUNT(*) FROM Reaccionar
         WHERE IDU = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS ReaccionesDadas,
        (SELECT COUNT(*) FROM Reaccionar r
         JOIN Publicacion p ON p.IDPub = r.IDPub
         WHERE p.IDU = p_id_usuario
           AND r.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS ReaccionesRecibidas,
        (SELECT COUNT(*) FROM Comentar
         WHERE IDU = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS TotalComentarios,
        (SELECT COUNT(*) FROM Compra
         WHERE IDUC = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS TotalCompras,
        (SELECT COALESCE(SUM(Precio * Cantidad), 0) FROM Compra
         WHERE IDUC = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS MontoGastado,
        (SELECT COUNT(*) FROM Contribucion
         WHERE IDU = p_id_usuario
           AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin) AS TotalContribuciones,
        (SELECT e.NombreComun
         FROM Compra c JOIN Especie e ON e.IDProd = c.IDProd
         WHERE c.IDUC = p_id_usuario
           AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
         GROUP BY e.IDProd, e.NombreComun
         ORDER BY SUM(c.Cantidad) DESC, e.NombreComun
         LIMIT 1) AS EspecieMasComprada,
        (SELECT SUM(c.Cantidad)
         FROM Compra c JOIN Especie e ON e.IDProd = c.IDProd
         WHERE c.IDUC = p_id_usuario
           AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
         GROUP BY e.IDProd, e.NombreComun
         ORDER BY SUM(c.Cantidad) DESC, e.NombreComun
         LIMIT 1) AS CantidadEspecieMasComprada,
        (SELECT e.NombreComun
         FROM Contribucion c JOIN Especie e ON e.IDProd = c.IDProd
         WHERE c.IDU = p_id_usuario
           AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
         GROUP BY e.IDProd, e.NombreComun
         ORDER BY COUNT(*) DESC, e.NombreComun
         LIMIT 1) AS EspecieMasContribuida,
        (SELECT COUNT(*)
         FROM Contribucion c JOIN Especie e ON e.IDProd = c.IDProd
         WHERE c.IDU = p_id_usuario
           AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
         GROUP BY e.IDProd, e.NombreComun
         ORDER BY COUNT(*) DESC, e.NombreComun
         LIMIT 1) AS CantidadEspecieMasContribuida;
END //

DROP TRIGGER IF EXISTS Pregunta6_producto_precio_au //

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
END //

DELIMITER ;
