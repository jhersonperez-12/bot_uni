# Resultados de la evaluación

## Diseño

- **15 preguntas** en `preguntas_prueba.csv`: 12 respondibles con los documentos
  (repartidas entre los 7 documentos con texto) y 3 de otros temas
  (`documento_esperado = ninguno`).
- Se ejecutó el pipeline completo (recuperación + redacción con `llama3.2:3b`)
  dos veces cambiando **un solo ajuste**: `FRAGMENTOS_A_RECUPERAR` de **4 a 2**.
  El tamaño del fragmento (600), la distancia máxima (0.62) y el modelo no
  cambiaron.
- Los datos crudos están en `corridas/base.csv` y `corridas/k2.csv`. La columna
  `calificacion` se marcó a mano comparando cada respuesta con
  `respuesta_esperada`: `correcta`, `parcial` o `incorrecta`.
  - La **pregunta 5** queda como `parcial` en ambas corridas porque la respuesta
    incluye el promedio correcto (3,5) pero antes dice que «no se requiere un
    promedio específico», lo que se contradice.
  - La **pregunta 6** es `correcta` con 4 fragmentos y `incorrecta` con 2
    (responde «No se menciona…» en lugar de explicar la exención de Pasto).
  - La **pregunta 12** es `incorrecta` en ambas corridas porque, aunque acierta
    la nota mínima (3,0), dice que no hay opción de habilitación y que la nota
    sería 0,0.
  - La **pregunta 7** responde bien el contenido (8 créditos) pero cita el
    documento equivocado (`Reglamento_Academico_Pregrado.pdf` en lugar de
    `Matricula_y_Aranceles.docx`); por eso el documento correcto en top-1 es
    11/12 aunque el contenido sea correcto.

### Comandos para reproducir

```bash
python evaluacion/evaluar.py --nombre base --n-resultados 4 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/evaluar.py --nombre k2   --n-resultados 2 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/resumir.py evaluacion/corridas/base.csv evaluacion/corridas/k2.csv
```

## Resultados

| Configuración | Documento correcto (top-1) | Documento en fragmentos | Correctas | Parciales | Incorrectas | Rechaza otros temas | Tiempo promedio |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base:** 4 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 10/12 | 1/12 | 1/12 | 3/3 | 31.37 s |
| **Ajuste:** 2 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 9/12 | 1/12 | 2/12 | 3/3 | 36.42 s |

Las cuatro medidas pedidas:

1. **En cuántas preguntas encuentra el documento correcto:** 11/12 en el primer
   lugar y 12/12 entre los fragmentos recuperados, en ambas configuraciones.
2. **Cuántas respuestas son correctas, parciales o incorrectas:** base 10 / 1 / 1;
   con 2 fragmentos 9 / 1 / 2 (sobre las 12 respondibles).
3. **Cuántas preguntas de otros temas rechaza:** 3/3 en ambas.
4. **Cuánto tarda en promedio:** 31.37 s con 4 fragmentos y 36.42 s con 2
   fragmentos (promedio de las 15 preguntas en estas corridas).

## Conclusión: con estos resultados nos quedamos con 4 fragmentos

Con `FRAGMENTOS_A_RECUPERAR = 4` se obtiene el mismo alcance de recuperación
(11/12 en top-1 y 12/12 entre los fragmentos), se rechazan igual las 3 preguntas
de otros temas y se responde correctamente una pregunta más que con 2 fragmentos
(10/12 frente a 9/12). Además, en estas corridas el promedio de respuesta fue
menor con 4 fragmentos (31.37 s frente a 36.42 s) y con 2 fragmentos falló la
pregunta 6. Por eso `config.py` queda con `FRAGMENTOS_A_RECUPERAR = 4`.

La pregunta 12 queda documentada como limitación conocida del modelo pequeño:
en ambas configuraciones confunde la habilitación con la pérdida por
inasistencia.
