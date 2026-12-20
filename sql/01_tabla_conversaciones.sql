-- Proyecto: Ori, asistente virtual de la Universidad Uni-Tech
-- Tabla donde el bot registra cada pregunta, SIN datos personales.
--
-- Crear la tabla (una sola vez):
--   "C:\Program Files\PostgreSQL\17\bin\psql.exe" -U postgres -d DB_BOT_UNI -f sql/01_tabla_conversaciones.sql
--
-- El código de persona es un hash corto del chat de Telegram: no se guardan
-- nombres, usuarios, teléfonos ni el id original del chat.

CREATE TABLE IF NOT EXISTS conversaciones (
    id               BIGSERIAL PRIMARY KEY,
    fecha_hora       TIMESTAMPTZ      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    codigo_persona   VARCHAR(20)      NOT NULL,
    pregunta         TEXT             NOT NULL,
    respuesta        TEXT             NOT NULL,
    documento_citado TEXT,
    distancia        DOUBLE PRECISION,
    respondida       BOOLEAN          NOT NULL,
    segundos         DOUBLE PRECISION NOT NULL,
    CONSTRAINT chk_segundos  CHECK (segundos >= 0),
    CONSTRAINT chk_distancia CHECK (distancia IS NULL OR distancia >= 0)
);

COMMENT ON TABLE  conversaciones                  IS 'Preguntas y respuestas anónimas hechas al bot Ori';
COMMENT ON COLUMN conversaciones.fecha_hora       IS 'Fecha y hora en que el bot recibió la pregunta';
COMMENT ON COLUMN conversaciones.codigo_persona   IS 'Código anónimo derivado del chat (hash), sin datos personales';
COMMENT ON COLUMN conversaciones.pregunta         IS 'Texto de la pregunta del estudiante';
COMMENT ON COLUMN conversaciones.respuesta        IS 'Texto de la respuesta enviada por el bot';
COMMENT ON COLUMN conversaciones.documento_citado IS 'Nombre del documento fuente de la respuesta; NULL si no se respondió';
COMMENT ON COLUMN conversaciones.distancia        IS 'Distancia coseno del fragmento más cercano (menor es más parecido)';
COMMENT ON COLUMN conversaciones.respondida       IS 'TRUE si la respuesta salió de los documentos; FALSE si fue rechazada';
COMMENT ON COLUMN conversaciones.segundos         IS 'Tiempo total de respuesta en segundos';

CREATE INDEX IF NOT EXISTS idx_conversaciones_fecha   ON conversaciones (fecha_hora);
CREATE INDEX IF NOT EXISTS idx_conversaciones_persona ON conversaciones (codigo_persona);
