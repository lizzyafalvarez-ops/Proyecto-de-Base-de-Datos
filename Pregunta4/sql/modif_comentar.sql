-- ============================================================
-- Migracion relacional de Comentar para hilos de conversacion
-- Esquema original: (IDU, IDPub) como clave primaria
-- Esquema objetivo: IDComentario como clave primaria e
-- IDComentarioPadre como relacion autorreferencial
-- ============================================================

USE AquaLife;

START TRANSACTION;

-- La clave primaria compuesta impide varios comentarios del mismo
-- usuario dentro de una misma publicacion.
ALTER TABLE Comentar
    DROP PRIMARY KEY;

-- AUTO_INCREMENT debe ser la nueva clave primaria.
ALTER TABLE Comentar
    ADD COLUMN IDComentario INT NOT NULL AUTO_INCREMENT FIRST;

ALTER TABLE Comentar
    ADD PRIMARY KEY (IDComentario);

-- Relaciones nuevas para representar respuestas y fecha.
ALTER TABLE Comentar
    ADD COLUMN IDComentarioPadre INT NULL AFTER IDComentario,
    ADD COLUMN Fecha DATE NOT NULL DEFAULT '2026-01-01' AFTER Comentario;

-- Los indices aceleran consultas por padre, publicacion y usuario.
ALTER TABLE Comentar
    ADD INDEX idx_comentar_padre (IDComentarioPadre),
    ADD INDEX idx_comentar_pub (IDPub),
    ADD INDEX idx_comentar_usuario (IDU);

-- Al eliminar un comentario padre se eliminan sus respuestas.
ALTER TABLE Comentar
    ADD CONSTRAINT fk_comentar_padre
    FOREIGN KEY (IDComentarioPadre)
    REFERENCES Comentar (IDComentario)
    ON DELETE CASCADE
    ON UPDATE CASCADE;

COMMIT;
