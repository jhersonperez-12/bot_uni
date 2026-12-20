-- Verificación de los requisitos de la muestra (no es una de las tres consultas):
-- al menos 30 preguntas hechas por 5 o más personas anónimas.
-- Ejecutar:  psql -U postgres -d DB_BOT_UNI -f sql/03_verificar_muestra.sql

SELECT COUNT(*)                      AS total_preguntas,
       COUNT(DISTINCT codigo_persona) AS personas_anonimas,
       MIN(fecha_hora) AT TIME ZONE 'America/Bogota' AS primera_pregunta,
       MAX(fecha_hora) AT TIME ZONE 'America/Bogota' AS ultima_pregunta
FROM conversaciones;
