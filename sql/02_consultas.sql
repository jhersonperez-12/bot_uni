-- Proyecto: Ori, asistente virtual de la Universidad Uni-Tech
-- Las tres preguntas pedidas sobre las conversaciones guardadas.
-- Ejecutar:  psql -U postgres -d DB_BOT_UNI -f sql/02_consultas.sql

-- 1. ¿Qué documentos se citan más?
-- Cuenta las respuestas que citaron cada documento y su porcentaje sobre el
-- total de respuestas respondidas. Los rechazos no tienen documento citado.
SELECT documento_citado,
       COUNT(*)                                            AS veces_citado,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS porcentaje
FROM conversaciones
WHERE respondida
  AND documento_citado IS NOT NULL
GROUP BY documento_citado
ORDER BY veces_citado DESC, documento_citado;


-- 2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?
-- Agrupa por día calendario de Colombia (America/Bogota), no por día UTC.
SELECT (fecha_hora AT TIME ZONE 'America/Bogota')::date AS dia,
       COUNT(*)                                        AS total_preguntas,
       COUNT(*) FILTER (WHERE NOT respondida)          AS sin_respuesta,
       ROUND(100.0 * COUNT(*) FILTER (WHERE NOT respondida) / COUNT(*), 1)
                                                       AS porcentaje_sin_respuesta
FROM conversaciones
GROUP BY 1
ORDER BY 1;


-- 3. ¿Cuáles preguntas quedaron sin respuesta?
-- Lista pregunta, código anónimo de quien la hizo, fecha y distancia mínima.
SELECT fecha_hora AT TIME ZONE 'America/Bogota' AS fecha_hora_colombia,
       codigo_persona,
       pregunta,
       ROUND(distancia::numeric, 3)             AS distancia
FROM conversaciones
WHERE NOT respondida
ORDER BY fecha_hora;
