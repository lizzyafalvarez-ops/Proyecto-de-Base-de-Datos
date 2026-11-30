-- ============================================================
-- Pregunta 4: Extensión de Comentar para conversaciones en hilos
-- ============================================================
--
-- Extiende la tabla existente Comentar para permitir conversaciones
-- en hilos (subcomentarios). Agrega:
--   - IDComentario: identificador único auto-incremental (PK)
--   - IDComentarioPadre: referencia al comentario padre (NULL = inicio de hilo)
--
-- Diseño: se extiende la tabla Comentar existente en lugar de crear
-- tablas paralelas, para cumplir con la orientación del proyecto.
--
-- COMPATIBILIDAD: Funciona en MySQL 5.7 y 8.0. Usa el enfoque de
-- tabla temporal para evitar problemas al modificar la clave primaria
-- cuando existen claves foráneas.
--
-- SUPOSICIÓN: Se ejecuta sobre el esquema original de Comentar
-- (PK compuesta IDU+IDPub, sin IDComentario).
-- ============================================================

USE AquaLife;

SET foreign_key_checks = 0;

-- ------------------------------------------------------------------
-- 1. Crear tabla temporal con el nuevo esquema
-- ------------------------------------------------------------------
CREATE TABLE Comentar_nuevo (
    IDComentario INT NOT NULL AUTO_INCREMENT,
    IDU INT NOT NULL,
    IDPub INT NOT NULL,
    Comentario VARCHAR(400) NOT NULL,
    IDComentarioPadre INT NULL,
    Fecha DATE NOT NULL DEFAULT '2026-01-01',
    PRIMARY KEY (IDComentario),
    FOREIGN KEY (IDU) REFERENCES Usuario(IDU),
    FOREIGN KEY (IDPub) REFERENCES Publicacion(IDPub),
    FOREIGN KEY (IDComentarioPadre) REFERENCES Comentar_nuevo(IDComentario) ON DELETE CASCADE,
    INDEX idx_comentar_padre (IDComentarioPadre),
    INDEX idx_comentar_pub (IDPub),
    INDEX idx_comentar_usuario (IDU)
);

-- ------------------------------------------------------------------
-- 2. Copiar datos existentes (todos inician hilos, padre = NULL)
-- ------------------------------------------------------------------
INSERT INTO Comentar_nuevo (IDU, IDPub, Comentario, IDComentarioPadre, Fecha)
SELECT IDU, IDPub, Comentario, NULL, '2026-01-01' FROM Comentar;

-- ------------------------------------------------------------------
-- 3. Dropear tabla original y renombrar la nueva
-- ------------------------------------------------------------------
DROP TABLE Comentar;
RENAME TABLE Comentar_nuevo TO Comentar;

SET foreign_key_checks = 1;

-- ------------------------------------------------------------------
-- 4. Trigger para prevenir ciclos en la jerarquía (INSERT)
-- ------------------------------------------------------------------

DELIMITER //

DROP TRIGGER IF EXISTS trg_comentar_no_ciclo //

CREATE TRIGGER trg_comentar_no_ciclo
BEFORE INSERT ON Comentar
FOR EACH ROW
BEGIN
    DECLARE v_padre_id INT;
    DECLARE v_profundidad INT DEFAULT 0;

    IF NEW.IDComentarioPadre IS NOT NULL THEN
        -- No permitir que un comentario sea su propio padre
        IF NEW.IDComentarioPadre = NEW.IDComentario THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Un comentario no puede ser su propio padre';
        END IF;

        -- Verificar ciclo ascendente: recorrer la cadena de padres hasta la raíz
        SET v_padre_id = NEW.IDComentarioPadre;
        WHILE v_padre_id IS NOT NULL AND v_profundidad < 100 DO
            SELECT IDComentarioPadre INTO v_padre_id
            FROM Comentar
            WHERE IDComentario = v_padre_id;

            IF v_padre_id = NEW.IDComentario THEN
                SIGNAL SQLSTATE '45000'
                    SET MESSAGE_TEXT = 'Se detectó un ciclo en la jerarquía de comentarios';
            END IF;

            SET v_profundidad = v_profundidad + 1;
        END WHILE;
    END IF;
END //

DROP TRIGGER IF EXISTS trg_comentar_no_ciclo_update //

CREATE TRIGGER trg_comentar_no_ciclo_update
BEFORE UPDATE ON Comentar
FOR EACH ROW
BEGIN
    DECLARE v_padre_id INT;
    DECLARE v_profundidad INT DEFAULT 0;

    IF NEW.IDComentarioPadre IS NOT NULL THEN
        -- No permitir que un comentario sea su propio padre
        IF NEW.IDComentarioPadre = NEW.IDComentario THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Un comentario no puede ser su propio padre';
        END IF;

        -- Verificar ciclo ascendente
        SET v_padre_id = NEW.IDComentarioPadre;
        WHILE v_padre_id IS NOT NULL AND v_profundidad < 100 DO
            SELECT IDComentarioPadre INTO v_padre_id
            FROM Comentar
            WHERE IDComentario = v_padre_id;

            IF v_padre_id = NEW.IDComentario THEN
                SIGNAL SQLSTATE '45000'
                    SET MESSAGE_TEXT = 'Se detectó un ciclo en la jerarquía de comentarios';
            END IF;

            SET v_profundidad = v_profundidad + 1;
        END WHILE;
    END IF;
END //

DELIMITER ;