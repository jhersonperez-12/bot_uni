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

### Comandos para reproducir

```bash
python evaluacion/evaluar.py --nombre base --n-resultados 4 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/evaluar.py --nombre k2   --n-resultados 2 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/resumir.py evaluacion/corridas/base.csv evaluacion/corridas/k2.csv
```

## Resultados

| Configuración | Documento correcto (top-1) | Documento en fragmentos | Correctas | Parciales | Incorrectas | Rechaza otros temas | Tiempo promedio |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base:** 4 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 10/12 | 1/12 | 1/12 | 3/3 | 51.24 s |
| **Ajuste (elegida):** 2 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 11/12 | 0/12 | 1/12 | 3/3 | 10.33 s |

Las cuatro medidas pedidas:

1. **En cuántas preguntas encuentra el documento correcto:** 11/12 en el primer
   lugar y 12/12 entre los fragmentos recuperados, en ambas configuraciones.
2. **Cuántas respuestas son correctas, parciales o incorrectas:** base 10 / 1 / 1;
   ajuste 11 / 0 / 1 (sobre las 12 respondibles).
3. **Cuántas preguntas de otros temas rechaza:** 3/3 en ambas.
4. **Cuánto tarda en promedio:** 51.24 s con 4 fragmentos y 10.33 s con 2
   fragmentos (promedio de las 15 preguntas).

## Conclusión: nos quedamos con 2 fragmentos

`FRAGMENTOS_A_RECUPERAR = 2` (ya está así en `config.py`) mantiene la misma
cobertura de recuperación (12/12 documentos correctos entre los fragmentos
entregados y 11/12 en top-1), rechaza las 3 preguntas ajenas, sube las respuestas
correctas de 10 a 11 y baja el tiempo promedio de 51.24 s a 10.33 s en este equipo
sin tarjeta gráfica, porque el modelo lee la mitad de contexto.

El intercambio es visible en dos preguntas:

- Con 2 fragmentos se corrigió la **pregunta 6** (recargo por extemporánea en
  Pasto): el contexto más corto evitó el distractor que llevó al modelo a decir
  "no se menciona".
- Con 2 fragmentos empeoró la **pregunta 12** (habilitación): el fragmento del
  artículo que explica la habilitación quedó fuera del contexto y el modelo la
  confundió con la pérdida por inasistencia. Con 4 fragmentos había respondido
  casi bien (faltó el tope de 4,0).

Se prefiere la ganancia de calidad y velocidad; la pregunta 12 queda documentada
como limitación conocida del modelo pequeño.
