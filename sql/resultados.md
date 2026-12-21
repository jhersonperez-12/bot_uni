# Resultados de las consultas SQL

> **Estado de la muestra:** al 20 de diciembre de 2026 la tabla `conversaciones`
> tiene **31 filas de 4 códigos anónimos distintos**. El grupo decidió dejar solo
> esas 4 personas. El punto 4 exige al menos 30 preguntas hechas por **5 o más
> personas**, así que el requisito de cantidad de personas todavía no se cumple.
> Además, 3 de esas filas (las tres veces que se preguntó «¿A qué hora atiende la
> biblioteca en Popayán?») coinciden con una pregunta de
> `evaluacion/preguntas_prueba.csv`, que no cuenta para la muestra; quedan
> **28 preguntas válidas**.

Reproducir con:

```bash
python sql/resultados.py
```

## 1. ¿Qué documentos se citan más?

| documento_citado | veces_citado | porcentaje |
| --- | --- | --- |
| Campus_y_Horarios.docx | 6 | 24.0 |
| Matricula_y_Aranceles.docx | 5 | 20.0 |
| Reglamento_Academico_Pregrado.pdf | 5 | 20.0 |
| Programa_Puntos_Uni-Tech.pdf | 4 | 16.0 |
| Politica_Cancelacion_Asignaturas.pdf | 3 | 12.0 |
| Preguntas_Frecuentes.docx | 2 | 8.0 |

**Explicación:** `Campus_y_Horarios.docx` es el documento más citado: 6 de las 25
respuestas con fuente (24,0 %), seguido de `Matricula_y_Aranceles.docx` y
`Reglamento_Academico_Pregrado.pdf`, con 5 citas cada uno (20,0 %).

## 2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?

| dia | total_preguntas | sin_respuesta | porcentaje_sin_respuesta |
| --- | --- | --- | --- |
| 2026-12-15 | 2 | 0 | 0.0 |
| 2026-12-19 | 7 | 5 | 71.4 |
| 2026-12-20 | 22 | 1 | 4.5 |

**Explicación:** el 19 de diciembre quedó sin respuesta el 71,4 % de las
preguntas (5 de 7), mientras que el 15 de diciembre fue el 0,0 % (0 de 2) y el
20 de diciembre bajó al 4,5 % (1 de 22).

## 3. ¿Cuáles preguntas quedaron sin respuesta?

| fecha_hora_colombia | codigo_persona | pregunta | distancia |
| --- | --- | --- | --- |
| 2026-12-19 22:13:06.057947 | anon-01dac189 | ¿Cuánto cuesta el crédito? |  |
| 2026-12-19 22:15:40.506677 | anon-64ec6a8b | ¿A qué hora atiende la biblioteca en Popayán? |  |
| 2026-12-19 22:15:47.130604 | anon-64ec6a8b | ¿Cómo cancelo una asignatura? |  |
| 2026-12-19 22:23:41.355949 | anon-01dac189 | Como se llama rector | 0.665 |
| 2026-12-19 22:23:51.899064 | anon-64ec6a8b | Usted me quiere? | 0.697 |
| 2026-12-20 15:30:03.602145 | anon-01dac189 | B | 0.780 |

**Explicación:** quedaron sin respuesta 6 preguntas: tres consultas válidas
durante las pruebas iniciales (sin distancia registrada), dos preguntas de temas
ajenos y una entrada sin sentido («B»), estas tres últimas rechazadas porque su
distancia superó la distancia máxima.

## Verificación de la muestra

| total_preguntas | personas_anonimas | primera_pregunta | ultima_pregunta |
| ---: | ---: | --- | --- |
| 31 | 4 | 2026-12-15 22:42:47 | 2026-12-20 15:52:59 |

- **Cumple el número de preguntas:** 31 ≥ 30.
- **No cumple las personas:** 4 < 5.
- **Preguntas válidas sin las de evaluación:** 28.
- **Privacidad:** la tabla no guarda nombres, usuarios ni `chat_id`; solo
  `codigo_persona`, que es un hash corto y estable del chat.
