-- ============================================================
-- AquaLife Pregunta 6 - objetos de configuración para Streamlit
-- ============================================================
--
-- Crea los objetos de base de datos necesarios para la aplicación
-- Streamlit de la Pregunta 6:
--   1. Procedimiento almacenado sp_analisis_usuario (definición
--      corregida, igual que en Pregunta3/consulta_g.sql).
--   2. Tabla Historial_Precios y trigger trg_auditoria_precios
--      (definición corregida, igual que en Pregunta3/consulta_f.sql).
--
-- Ejecutar manualmente sobre la base AquaLife:
--   mysql -uroot -proot AquaLife < Pregunta6/Pregunta6.sql
-- ============================================================

USE AquaLife;

SET foreign_key_checks = 0;

-- ------------------------------------------------------------------
-- 1. Procedimiento almacenado sp_analisis_usuario
--    (corregido: usa columnas Fecha de Publicacion y Comentar)
-- ------------------------------------------------------------------

DROP PROCEDURE IF EXISTS sp_analisis_usuario;

DELIMITER //

CREATE PROCEDURE sp_analisis_usuario(
    IN p_id_usuario INT,
    IN p_fecha_inicio DATE,
    IN p_fecha_fin DATE
)
BEGIN

    -- Variables para almacenar los resultados
    DECLARE v_total_publicaciones INT DEFAULT 0;
    DECLARE v_total_reacciones_dadas INT DEFAULT 0;
    DECLARE v_total_reacciones_recibidas INT DEFAULT 0;
    DECLARE v_total_comentarios INT DEFAULT 0;
    DECLARE v_total_compras INT DEFAULT 0;
    DECLARE v_monto_gastado DECIMAL(14,2) DEFAULT 0;
    DECLARE v_total_contribuciones INT DEFAULT 0;

    DECLARE v_especie_mas_comprada VARCHAR(40) DEFAULT NULL;
    DECLARE v_cantidad_especie_mas_comprada BIGINT DEFAULT 0;

    DECLARE v_especie_mas_contribuida VARCHAR(40) DEFAULT NULL;
    DECLARE v_cantidad_especie_mas_contribuida INT DEFAULT 0;

    -- Validar el intervalo de fechas
    IF p_fecha_inicio IS NULL OR p_fecha_fin IS NULL
       OR p_fecha_inicio > p_fecha_fin THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El intervalo de fechas no es valido';

    END IF;

    -- 1. TOTAL DE PUBLICACIONES DEL USUARIO

    SELECT COUNT(*)
    INTO v_total_publicaciones
    FROM Publicacion
    WHERE IDU = p_id_usuario
      AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 2. TOTAL DE REACCIONES DADAS

    SELECT COUNT(*)
    INTO v_total_reacciones_dadas
    FROM Reaccionar
    WHERE IDU = p_id_usuario
      AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 3. TOTAL DE REACCIONES RECIBIDAS

    SELECT COUNT(*)
    INTO v_total_reacciones_recibidas
    FROM Reaccionar r
        INNER JOIN Publicacion p
            ON r.IDPub = p.IDPub
    WHERE p.IDU = p_id_usuario
      AND r.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 4. TOTAL DE COMENTARIOS DEL USUARIO

    SELECT COUNT(*)
    INTO v_total_comentarios
    FROM Comentar
    WHERE IDU = p_id_usuario
      AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 5. TOTAL DE COMPRAS Y MONTO GASTADO

    SELECT
        COUNT(*),
        COALESCE(SUM(Precio * Cantidad), 0)
    INTO
        v_total_compras,
        v_monto_gastado
    FROM Compra
    WHERE IDUC = p_id_usuario
      AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 6. TOTAL DE CONTRIBUCIONES DEL USUARIO

    SELECT COUNT(*)
    INTO v_total_contribuciones
    FROM Contribucion
    WHERE IDU = p_id_usuario
      AND Fecha BETWEEN p_fecha_inicio AND p_fecha_fin;


    -- 7. ESPECIE MAS COMPRADA
    -- Se agrupan las compras de una misma especie
    -- y se suman sus cantidades.

    SET v_especie_mas_comprada = (
        SELECT e.NombreComun
        FROM Compra c
        INNER JOIN Especie e
            ON c.IDProd = e.IDProd
        WHERE c.IDUC = p_id_usuario
          AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
        GROUP BY e.IDProd, e.NombreComun
        ORDER BY SUM(c.Cantidad) DESC, e.NombreComun ASC
        LIMIT 1
    );

    SET v_cantidad_especie_mas_comprada = (
        SELECT SUM(c.Cantidad)
        FROM Compra c
        INNER JOIN Especie e
            ON c.IDProd = e.IDProd
        WHERE c.IDUC = p_id_usuario
          AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
        GROUP BY e.IDProd, e.NombreComun
        ORDER BY SUM(c.Cantidad) DESC, e.NombreComun ASC
        LIMIT 1
    );


    -- 8. ESPECIE MAS CONTRIBUIDA
    -- Se cuenta cuantas contribuciones realizó el usuario
    -- para cada especie dentro del intervalo.

    SET v_especie_mas_contribuida = (
        SELECT e.NombreComun
        FROM Contribucion c
        INNER JOIN Especie e
            ON c.IDProd = e.IDProd
        WHERE c.IDU = p_id_usuario
          AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
        GROUP BY e.IDProd, e.NombreComun
        ORDER BY COUNT(*) DESC, e.NombreComun ASC
        LIMIT 1
    );

    SET v_cantidad_especie_mas_contribuida = (
        SELECT COUNT(*)
        FROM Contribucion c
        INNER JOIN Especie e
            ON c.IDProd = e.IDProd
        WHERE c.IDU = p_id_usuario
          AND c.Fecha BETWEEN p_fecha_inicio AND p_fecha_fin
        GROUP BY e.IDProd, e.NombreComun
        ORDER BY COUNT(*) DESC, e.NombreComun ASC
        LIMIT 1
    );


    -- 9. DEVOLVER TODOS LOS RESULTADOS

    SELECT
        p_id_usuario AS IDUsuario,
        p_fecha_inicio AS FechaInicio,
        p_fecha_fin AS FechaFin,
        v_total_publicaciones AS TotalPublicaciones,
        v_total_reacciones_dadas AS ReaccionesDadas,
        v_total_reacciones_recibidas AS ReaccionesRecibidas,
        v_total_comentarios AS TotalComentarios,
        v_total_compras AS TotalCompras,
        v_monto_gastado AS MontoGastado,
        v_total_contribuciones AS TotalContribuciones,
        v_especie_mas_comprada AS EspecieMasComprada,
        v_cantidad_especie_mas_comprada AS CantidadEspecieMasComprada,
        v_especie_mas_contribuida AS EspecieMasContribuida,
        v_cantidad_especie_mas_contribuida AS CantidadEspecieMasContribuida;

END //

DELIMITER ;

-- ------------------------------------------------------------------
-- 2. Tabla Historial_Precios (definición de consulta 3f)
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
-- 3. Trigger trg_auditoria_precios (definición de consulta 3f)
-- ------------------------------------------------------------------

DROP TRIGGER IF EXISTS trg_auditoria_precios;

DELIMITER //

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
END //

DELIMITER ;

SET foreign_key_checks = 1;
