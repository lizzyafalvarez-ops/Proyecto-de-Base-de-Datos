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
-- tablas paralelas, para mantener todos los comentarios (simples y
-- respuestas) en una sola estructura y cumplir con la orientación de
-- "modificar el diseño de la base de datos relacional".
-- ============================================================

USE AquaLife;

-- ------------------------------------------------------------------
-- 1. Agregar columnas a Comentar (si no existen)
-- ------------------------------------------------------------------
ALTER TABLE Comentar
    ADD COLUMN IF NOT EXISTS IDComentario INT NOT NULL AUTO_INCREMENT FIRST,
    ADD COLUMN IF NOT EXISTS IDComentarioPadre INT NULL AFTER Comentario,
    ADD COLUMN IF NOT EXISTS Fecha DATE NOT NULL AFTER IDComentarioPadre;

-- Nota: MySQL no permite ADD COLUMN IF NOT EXISTS en todas las versiones.
-- Si falla, ejecutar los ALTER por separado.

-- ------------------------------------------------------------------
-- 2. Ajustar claves: IDComentario como PK, IDComentarioPadre como FK auto-referencial
-- ------------------------------------------------------------------
-- Eliminar PK compuesta anterior si existe
ALTER TABLE Comentar DROP PRIMARY KEY;

-- Agregar PK en IDComentario
ALTER TABLE Comentar
    MODIFY COLUMN IDComentario INT NOT NULL AUTO_INCREMENT,
    ADD PRIMARY KEY (IDComentario);

-- Agregar FK auto-referencial para IDComentarioPadre
ALTER TABLE Comentar
    ADD CONSTRAINT fk_comentario_padre
        FOREIGN KEY (IDComentarioPadre)
        REFERENCES Comentar(IDComentario)
        ON DELETE CASCADE ON UPDATE CASCADE;

-- ------------------------------------------------------------------
-- 3. Trigger para prevenir ciclos en la jerarquía de comentarios
-- ------------------------------------------------------------------
DELIMITER //

DROP TRIGGER IF EXISTS trg_comentar_no_ciclo //

CREATE TRIGGER trg_comentar_no_ciclo
BEFORE INSERT ON Comentar
FOR EACH ROW
BEGIN
    DECLARE v_padre_id INT;
    DECLARE v_abuelo_id INT;
    DECLARE v_profundidad INT DEFAULT 0;
    DECLARE v_max_profundidad INT DEFAULT 100;

    -- Si no tiene padre, no hay ciclo posible
    IF NEW.IDComentarioPadre IS NULL THEN
        LEAVE main_check;
    END IF;

    -- Verificar que el padre exista
    SELECT IDComentario INTO v_padre_id
    FROM Comentar
    WHERE IDComentario = NEW.IDComentarioPadre;

    IF v_padre_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El comentario padre no existe';
    END IF;

    -- No permitir que un comentario sea su propio padre
    IF NEW.IDComentarioPadre = NEW.IDComentario THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Un comentario no puede ser su propio padre';
    END IF;

    -- Verificar ciclo ascendente: recorrer la cadena de padres hasta la raíz
    main_check: BEGIN
        SET v_abuelo_id = NEW.IDComentarioPadre;
        WHILE v_abuelo_id IS NOT NULL AND v_profundidad < v_max_profundidad DO
            SELECT IDComentarioPadre INTO v_abuelo_id
            FROM Comentar
            WHERE IDComentario = v_abuelo_id;

            IF v_abuelo_id = NEW.IDComentario THEN
                SIGNAL SQLSTATE '45000'
                    SET MESSAGE_TEXT = 'Se detectó un ciclo en la jerarquía de comentarios';
            END IF;

            SET v_profundidad = v_profundidad + 1;
        END WHILE;
    END;

END//

DROP TRIGGER IF EXISTS trg_comentar_no_ciclo_update //

CREATE TRIGGER trg_comentar_no_ciclo_update
BEFORE UPDATE ON Comentar
FOR EACH ROW
BEGIN
    DECLARE v_padre_id INT;
    DECLARE v_abuelo_id INT;
    DECLARE v_profundidad INT DEFAULT 0;
    DECLARE v_max_profundidad INT DEFAULT 100;

    IF NEW.IDComentarioPadre IS NULL THEN
        LEAVE main_check_update;
    END IF;

    IF NEW.IDComentarioPadre = NEW.IDComentario THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Un comentario no puede ser su propio padre';
    END IF;

    main_check_update: BEGIN
        SET v_abuelo_id = NEW.IDComentarioPadre;
        WHILE v_abuelo_id IS NOT NULL AND v_profundidad < v_max_profundidad DO
            SELECT IDComentarioPadre INTO v_abuelo_id
            FROM Comentar
            WHERE IDComentario = v_abuelo_id;

            IF v_abuelo_id = NEW.IDComentario THEN
                SIGNAL SQLSTATE '45000'
                    SET MESSAGE_TEXT = 'Se detectó un ciclo en la jerarquía de comentarios';
            END IF;

            SET v_profundidad = v_profundidad + 1;
        END WHILE;
    END;

END//

DELIMITER ;

-- ------------------------------------------------------------------
-- 4. Índices para mejorar consultas jerárquicas
-- ------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_comentar_padre ON Comentar(IDComentarioPadre);
CREATE INDEX IF NOT EXISTS idx_comentar_pub ON Comentar(IDPub);
CREATE INDEX IF NOT EXISTS idx_comentar_usuario ON Comentar(IDU);
