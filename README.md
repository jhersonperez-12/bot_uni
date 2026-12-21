# Ori — asistente virtual de la Universidad Uni-Tech sobre documentos

**Ori** es el asistente de consulta de la **Universidad Uni-Tech**. Atiende por
Telegram preguntas de estudiantes sobre **campus y horarios, matrícula y
aranceles, trámites académicos, reglamentos, bienestar y el Programa Puntos
Uni-Tech**, usando únicamente la información de siete documentos institucionales
públicos (Word y PDF).

El proyecto aplica **RAG** (*Retrieval-Augmented Generation*, generación aumentada
por recuperación): el modelo de lenguaje no responde de memoria; primero se
buscan en una base vectorial (ChromaDB) los fragmentos más parecidos a la
pregunta y luego el modelo de Ollama redacta la respuesta leyendo solo esos
fragmentos. Si la pregunta se parece demasiado poco a los documentos, Ori la
rechaza sin consultar al modelo. Cada respuesta cita su documento fuente y cada
pregunta se registra de forma anónima en PostgreSQL.

## Enlaces

- **Repositorio:** <https://github.com/jhersonperez-12/bot_uni>
- **Carpeta de documentos (Google Drive, acceso público con el enlace):**
  <https://drive.google.com/drive/folders/1k4Y0okezL-6m_F6R6_5wXKvmW7WWc5a1?usp=sharing>
- **Video de sustentación:** <https://drive.google.com/drive/folders/1DCjeBwaihhhVpMsj7RmqeubttnKp6gHv?usp=sharing>

## 1. Tema y documentos

**Tema:** consulta de informacion de la Universidad Uni-Tech mediante un asistente en Telegram, con registro anónimo de conversaciones en PostgreSQL.

Los documentos están en la carpeta pública de Google Drive indicada arriba y
`python indexar.py` deja una copia local en `documentos/` (esa copia no se sube
a GitHub).

| Documento | Tipo | Páginas | Tema | Fuente |
|---|---|---:|---|---|
| `Campus_y_Horarios.docx` | Word | 6 | 40 puntos de atención en 8 sedes y horarios (Pasto, Popayán, Ipiales, Tumaco, etc.) | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Matricula_y_Aranceles.docx` | Word | 2 | Matrícula, calendario, créditos mínimos, recargos y aranceles | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Preguntas_Frecuentes.docx` | Word | 2 | Carné, objetos perdidos, certificados, cursos, PQRS y otros trámites | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Guia_Tramites_Academicos.pdf` | PDF con texto seleccionable | 5 | Homologación, cambio de programa, becas, certificados y grado | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Politica_Cancelacion_Asignaturas.pdf` | PDF con texto seleccionable | 2 | Cancelación de asignaturas, plazos y reversión de pagos | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Programa_Puntos_Uni-Tech.pdf` | PDF con texto seleccionable | 2 | Términos y condiciones del Programa Puntos Uni-Tech | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| `Reglamento_Academico_Pregrado.pdf` | PDF con texto seleccionable | 5 | Reglamento académico de pregrado (artículos 1 a 50) | Universidad Uni-Tech, documento institucional público para estudiantes, carpeta de Drive del proyecto |
| **Total documentos con texto** | **3 Word + 4 PDF** | **24** | Cumple el mínimo de 5 documentos y 20 páginas | |
| `Afiche_Puertas_Abiertas_escaneado.pdf` | PDF escaneado (sin texto) | 1 | Afiche de puertas abiertas | Universidad Uni-Tech. **No cuenta** para los 24 requisitorios: es el documento escaneado reservado para el bono opcional de OCR |

Los PDF llevan el pie «Documento público para estudiantes» y metadatos de autor
«Universidad Uni-Tech»; los documentos no contienen nombres, cédulas, teléfonos
ni otros datos personales (solo correos institucionales genéricos del dominio
`unitech.example`).

## 2. Cómo funciona

```
INDEXACIÓN (una vez, o cuando cambian los documentos):  python indexar.py
┌────────────────┐   ┌─────────────┐   ┌───────────────┐   ┌───────────────┐   ┌──────────────────┐   ┌─────────────────┐
│  Google Drive  │──►│ 0. Drive    │──►│ 1. Extraer    │──►│ 2. Fragmentar │──►│ 3. Vectorizar    │──►│ 4. Guardar      │
│  Word y PDF    │   │ copia local │   │ texto por     │   │ trozos de     │   │ embeddinggemma   │   │ ChromaDB        │
│  públicos      │   │ documentos/ │   │ página/sección│   │ hasta 600 car.│   │ (768 números)    │   │ base_vectorial/ │
└────────────────┘   └─────────────┘   └───────────────┘   └───────────────┘   └──────────────────┘   └─────────────────┘

CADA PREGUNTA:  bot_telegram.py / preguntar.py
┌──────────┐   ┌────────────┐   ┌────────────────────┐   ┌─────────────────────┐   ┌──────────────────────┐   ┌─────────────────────┐
│ Telegram │──►│ vectorizar │──►│ buscar los 4       │──►│ ¿distancia > 0.62?  │──►│ Ollama redacta solo  │──►│ respuesta + fuente  │
│ pregunta │   │ la pregunta│   │ fragmentos cercanos│   │ sí: rechazar sin LLM│   │ con el CONTEXTO      │   │ y registro anónimo  │
└──────────┘   └────────────┘   └────────────────────┘   └─────────────────────┘   └──────────────────────┘   └─────────┬───────────┘
                                                                                                                        │
                                                                                                                        ▼
                                                                                                            ┌────────────────────────┐
                                                                                                            │ PostgreSQL             │
                                                                                                            │ conversaciones (anón.) │
                                                                                                            └────────────────────────┘
```

- `rag/drive.py` (paso 0) descarga los documentos de la carpeta de Drive.
- `rag/extraer.py` (paso 1) convierte Word y PDF en bloques con su procedencia.
- `rag/fragmentar.py` (paso 2) parte el texto en fragmentos de hasta 600
  caracteres, con solapamiento y encabezado de origen.
- `rag/vectorizar.py` (paso 3) convierte cada fragmento en un vector de 768
  números con `embeddinggemma` de Ollama.
- `rag/base_vectorial.py` (paso 4) guarda y busca en ChromaDB por distancia
  coseno.
- `rag/responder.py` (paso 5) aplica el umbral, arma el contexto y redacta la
  respuesta con `llama3.2:3b`; el bot añade la fuente citada.
- `rag/registro.py` guarda cada pregunta atendida en PostgreSQL con un código
  anónimo (hash del chat); no guarda nombres, usuarios ni `chat_id`.
- `bot_telegram.py` es el canal de Telegram (sondeo con `python-telegram-bot`);
  `preguntar.py` permite probar el mismo núcleo en la consola.

## 3. Estructura del repositorio

```
bot_uni/
├── documentos/                  copia local de los documentos traídos de Drive (ignorada por Git)
├── rag/
│   ├── drive.py                 paso 0: Google Drive → documentos/
│   ├── extraer.py               paso 1: Word y PDF → bloques de texto
│   ├── fragmentar.py            paso 2: bloques → fragmentos de hasta 600 caracteres
│   ├── vectorizar.py            paso 3: texto → vectores con Ollama
│   ├── base_vectorial.py        paso 4: guardar y buscar en ChromaDB
│   ├── responder.py             paso 5: RAG (buscar + redactar con el modelo)
│   └── registro.py              guarda conversaciones anónimas en PostgreSQL
├── evaluacion/
│   ├── preguntas_prueba.csv     15 preguntas (12 respondibles + 3 de otros temas)
│   ├── evaluar.py               ejecuta las 15 preguntas y guarda un CSV
│   ├── resumir.py               calcula las cuatro medidas de una corrida
│   ├── resultados.md            tabla comparativa, conclusiones y criterios de calificación
│   └── corridas/base.csv, k2.csv  datos crudos calificados de las dos corridas
├── sql/
│   ├── 01_tabla_conversaciones.sql  CREATE TABLE de conversaciones (sin datos personales)
│   ├── 02_consultas.sql             las tres consultas obligatorias
│   ├── 03_verificar_muestra.sql     conteo de preguntas y personas anónimas
│   ├── resultados.py                ejecuta las tres consultas y las imprime en Markdown
│   └── resultados.md                resultados actuales y su explicación
├── config.py                    enlace de Drive, modelos y parámetros del RAG
├── indexar.py                   corre los pasos 0 a 4 de una vez
├── bot_telegram.py              Ori en Telegram
├── preguntar.py                 conversación con Ori en la consola
├── ver_vector.py                muestra un texto convertido en vector
├── ver_base.py                  muestra los fragmentos guardados y sus vectores
├── comparar_modelos.py          compara modelos de Ollama con la misma pregunta
├── comparar_busquedas.py        búsqueda exacta por palabra vs. búsqueda semántica
├── requirements.txt             librerías de Python
└── .env.example                 plantilla de configuración (copiar a .env)
```

## 4. Requisitos

1. [Git](https://git-scm.com/downloads) (en Windows incluye Git Bash).
2. [Python 3.12](https://www.python.org/downloads/release/python-31210/).
3. [Ollama](https://ollama.com/download) instalado y corriendo. Descargue los
   dos modelos que usa la evaluación (una sola vez):

   ```bash
   ollama pull embeddinggemma
   ollama pull llama3.2:3b
   ```

   `embeddinggemma` convierte texto en vectores y `llama3.2:3b` redacta las
   respuestas. Si su equipo tiene más memoria puede usar otro modelo de los que
   aparecen en `.env.example` y en "Parámetros".
4. Una cuenta de Telegram y un bot creado con `@BotFather` (pasos más abajo).
5. [PostgreSQL](https://www.postgresql.org/download/) (probado con PostgreSQL 17)
   para guardar las conversaciones. Se necesita el cliente `psql`.

## 5. Instalación y ejecución paso a paso

Todos los comandos se escriben en **Git Bash** dentro de la carpeta del proyecto.

### 5.1 Clonar e instalar

```bash
git clone https://github.com/jhersonperez-12/bot_uni.git
cd bot_uni
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

En Windows también puede usar PowerShell: `.venv\Scripts\Activate.ps1`.

### 5.2 Configurar `.env`

Edite `.env` (no se sube a GitHub) y complete:

| Variable | Qué es |
|---|---|
| `TELEGRAM_TOKEN` | Token que entrega `@BotFather` al crear el bot con `/newbot`. |
| `MODELO_LLM` | Modelo que redacta. El proyecto se evaluó con `llama3.2:3b`. |
| `DATABASE_URL` | Conexión PostgreSQL, por ejemplo `postgresql://postgres:SU_CLAVE@localhost:5432/DB_BOT_UNI`. |
| `ANON_SALT` | Frase secreta propia para calcular el código anónimo de persona. |
| `CARPETA_DRIVE` | Opcional. Si se omite, se usa la carpeta pública de Uni-Tech definida en `config.py`. |

### 5.3 Crear la base de datos y la tabla

Con PostgreSQL encendido, desde Git Bash (si `psql` no está en el PATH, use la
ruta completa, por ejemplo `"/c/Program Files/PostgreSQL/17/bin/psql.exe"`):

```bash
psql -U postgres -c "CREATE DATABASE \"DB_BOT_UNI\";"
psql -U postgres -d DB_BOT_UNI -f sql/01_tabla_conversaciones.sql
```

`psql` le pedirá la clave del usuario `postgres`. Ajuste `DATABASE_URL` en
`.env` con ese usuario, su clave, el puerto y el nombre `DB_BOT_UNI`.

### 5.4 Indexar los documentos

```bash
python indexar.py
```

Este comando descarga los documentos de Drive (8 archivos), extrae el texto,
fragmenta, vectoriza y reconstruye la colección `universidad` en
`base_vectorial/`. La salida esperada es similar a:

```
0. Drive:      conectando... (puede tardar medio minuto)
0. Drive:      8 documentos copiados en documentos/
  AVISO: Afiche_Puertas_Abiertas_escaneado.pdf no tiene texto (¿es un escaneo?). Necesitaría OCR.
1. Extraer:    42 bloques de texto
2. Fragmentar: 102 fragmentos
3. Vectorizar: 102 vectores de 768 números cada uno
4. Guardar:    102 fragmentos en la base vectorial
Listo en 149.5 segundos.
```

### 5.5 Crear el bot en Telegram y ejecutarlo

1. En Telegram abra `@BotFather`, envíe `/newbot` y elija un nombre visible
   (por ejemplo `Ori Uni-Tech`) y un usuario que termine en `bot`.
2. Copie el token que entrega BotFather en `TELEGRAM_TOKEN=` del archivo `.env`.
3. Con la base vectorial ya creada, corra:

   ```bash
   python bot_telegram.py
   ```

4. Abra el enlace `t.me/...` que entregó BotFather y envíe `/start`.

El bot saluda, muestra botones con preguntas de ejemplo, indica
«escribiendo…» mientras Ollama redacta, responde solo con los documentos y cita
el documento fuente. Se detiene con `Ctrl+C`; funciona por sondeo, así que debe
estar corriendo para responder.

### 5.6 Probar sin Telegram y con otros comandos

```bash
python preguntar.py
# o una sola pregunta:
python -m rag.responder "¿Cuánto cuesta y cuánto tarda el certificado de estudios?"
# muestra los fragmentos más cercanos (sin llamar al modelo):
python -m rag.base_vectorial "¿A qué hora atiende la biblioteca en Popayán?"
# explora la base y la comparación de búsquedas:
python ver_base.py
python ver_base.py frag-0000
python ver_vector.py
python comparar_busquedas.py
```

## 6. Parámetros, umbral y modelos

Los parámetros están en `config.py` (y los modelos se pueden fijar en `.env`):

| Parámetro | Valor | Qué hace |
|---|---:|---|
| `CARPETA_DRIVE` | enlace de Drive | Carpeta de donde se traen los documentos. |
| `TAMANO_FRAGMENTO` | 600 | Máximo de caracteres por fragmento. Si cambia, hay que correr `python indexar.py`. |
| `FRAGMENTOS_A_RECUPERAR` | 4 | Cuántos fragmentos recibe el modelo como contexto. |
| `DISTANCIA_MAXIMA` | 0.62 | Si el fragmento más cercano está más lejos, Ori rechaza sin llamar al modelo. |
| `MODELO_LLM` | `llama3.2:3b` en `.env` | Modelo que redacta (si falta, `config.py` usa `gemma3:4b`). |
| `MODELO_EMBEDDINGS` | `embeddinggemma` | Modelo que convierte texto en vectores. |

### Por qué `DISTANCIA_MAXIMA = 0.62`

Las distancias del fragmento más cercano en las 15 preguntas de evaluación
separan claramente los dos grupos:

- **12 preguntas respondibles:** la distancia más grande al fragmento correcto
  fue **0.4921** (pregunta 3, reversión de pagos). Todas quedaron por debajo de
  0.50 y deben ser respondidas.
- **3 preguntas de otros temas:** la distancia más pequeña fue **0.7172**
  (pregunta 13, bandeja paisa). Todas quedaron por encima de 0.71 y deben ser
  rechazadas sin consultar al modelo.

El umbral **0.62** queda en la zona de separación: deja un margen de 0.128 por
encima de la respondible más lejana y de 0.097 por debajo de la ajena más
cercana. Si se cambian los documentos o el modelo de embeddings, hay que volver
a medir las distancias y recalibrar este valor.

### Modelos según la memoria RAM

| Memoria RAM | Modelo | Descarga |
|---|---|---:|
| 8 GB o menos | `llama3.2:3b` (usado y evaluado en este trabajo) | 2 GB |
| 9 a 15 GB | `gemma3:4b` (el de clase) | 3,4 GB |
| 16 o 24 GB | `gemma4:12b` | 8 GB |
| 32 GB o más | `gemma4:26b` | 18 GB |

Descargue el modelo elegido con `ollama pull MODELO` y cámbielo en `.env` con
`MODELO_LLM=...`. Para comparar modelos ya descargados con la misma pregunta:

```bash
python comparar_modelos.py
```

La pregunta de comparación es «Vivo en Pasto y voy a matricular 12 créditos. Mi
promedio es 4,2. ¿Me cobran recargo por extemporánea?»; la respuesta correcta es
que no, porque en Pasto están exentos los estudiantes con promedio 4,0 o más.

## 7. Evaluación del asistente

- **15 preguntas** en `evaluacion/preguntas_prueba.csv` con las columnas
  `pregunta`, `respuesta_esperada` y `documento_esperado`: 12 respondibles con
  los documentos y 3 de otros temas (`documento_esperado = ninguno`).
- Se ejecutó el pipeline completo dos veces cambiando **un solo ajuste**:
  `FRAGMENTOS_A_RECUPERAR` de **4 a 2**, dejando fijos el tamaño de fragmento
  (600), el umbral (0.62) y el modelo (`llama3.2:3b`).
- La columna `calificacion` de los CSV crudos se marcó a mano contra
  `respuesta_esperada` como `correcta`, `parcial` o `incorrecta`.

Comandos para reproducir:

```bash
python evaluacion/evaluar.py --nombre base --n-resultados 4 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/evaluar.py --nombre k2   --n-resultados 2 --distancia 0.62 --modelo llama3.2:3b
python evaluacion/resumir.py evaluacion/corridas/base.csv evaluacion/corridas/k2.csv
```

Al ejecutar `evaluar.py` por primera vez la columna `calificacion` sale vacía;
se califica a mano comparando cada respuesta con la esperada. Los datos crudos
calificados de este trabajo están en `evaluacion/corridas/base.csv` y
`evaluacion/corridas/k2.csv`, y el análisis completo en
[`evaluacion/resultados.md`](evaluacion/resultados.md).

### Resultados de las dos corridas

| Configuración | Documento correcto (top-1) | Documento en fragmentos | Correctas | Parciales | Incorrectas | Rechaza otros temas | Tiempo promedio |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base:** 4 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 10/12 | 1/12 | 1/12 | 3/3 | 31.37 s |
| **Ajuste:** 2 fragmentos, `llama3.2:3b`, umbral 0.62 | 11/12 | 12/12 | 9/12 | 1/12 | 2/12 | 3/3 | 36.42 s |

Las cuatro medidas pedidas:

1. **En cuántas preguntas encuentra el documento correcto:** 11/12 en top-1 y
   12/12 entre los fragmentos recuperados, en ambas configuraciones.
2. **Respuestas correctas, parciales o incorrectas:** base 10 / 1 / 1; con 2
   fragmentos 9 / 1 / 2 (sobre las 12 respondibles).
3. **Preguntas de otros temas rechazadas:** 3/3 en ambas.
4. **Tiempo promedio:** 31.37 s con 4 fragmentos y 36.42 s con 2 fragmentos
   (promedio de las 15 preguntas en estas corridas).

**Conclusión: nos quedamos con 4 fragmentos**
(`FRAGMENTOS_A_RECUPERAR = 4` en `config.py`). Con 4 fragmentos se mantiene el
mismo alcance de recuperación y de rechazo, se responde correctamente una
pregunta más que con 2 (10/12 frente a 9/12; con 2 falla la pregunta 6 sobre la
exención de recargo en Pasto) y el promedio de respuesta fue menor en estas
corridas (31.37 s frente a 36.42 s).

Detalles de calificación:

- **Pregunta 5:** `parcial` en ambas corridas porque incluye el promedio correcto
  (3,5) pero se contradice al decir que «no se requiere un promedio específico».
- **Pregunta 6:** `correcta` con 4 fragmentos; `incorrecta` con 2 porque
  responde «No se menciona…» en lugar de explicar la exención.
- **Pregunta 12:** `incorrecta` en ambas porque, aunque acierta la nota mínima
  (3,0), dice que no hay derecho a habilitación y que la nota sería 0,0.
- **Pregunta 7:** el contenido es correcto (8 créditos) pero cita
  `Reglamento_Academico_Pregrado.pdf` en vez de `Matricula_y_Aranceles.docx`;
  por eso el documento correcto en top-1 es 11/12.

## 8. Conversaciones en PostgreSQL y resultados de las consultas

El bot guarda **cada pregunta real** (no saludos ni despedidas) en la tabla
`conversaciones` definida en `sql/01_tabla_conversaciones.sql`, con:
`fecha_hora`, `codigo_persona` (hash anónimo del chat), `pregunta`, `respuesta`,
`documento_citado`, `distancia`, `respondida` y `segundos`. **No guarda nombres,
usuarios de Telegram ni `chat_id`**. El mensaje de bienvenida avisa que las
preguntas y respuestas quedan registradas de forma anónima.

Para verificar la muestra y reproducir las consultas:

```bash
psql -U postgres -d DB_BOT_UNI -f sql/03_verificar_muestra.sql
python sql/resultados.py
```

El detalle actual está en [`sql/resultados.md`](sql/resultados.md).

**Estado de la muestra:** hay **31 filas de 4 códigos anónimos distintos**; 3 de
esas filas coinciden con una pregunta de la evaluación (no cuenta para la
muestra), por lo que quedan **28 preguntas válidas**. El grupo decidió dejar
únicamente esas 4 personas, así que el mínimo de 5 personas del punto 4 **no se
alcanza** y se documenta como limitación.

### 1. ¿Qué documentos se citan más?

| documento_citado | veces_citado | porcentaje |
|---|---:|---:|
| Campus_y_Horarios.docx | 6 | 24.0 |
| Matricula_y_Aranceles.docx | 5 | 20.0 |
| Reglamento_Academico_Pregrado.pdf | 5 | 20.0 |
| Programa_Puntos_Uni-Tech.pdf | 4 | 16.0 |
| Politica_Cancelacion_Asignaturas.pdf | 3 | 12.0 |
| Preguntas_Frecuentes.docx | 2 | 8.0 |

**Explicación:** `Campus_y_Horarios.docx` es el documento más citado: 6 de las
25 respuestas con fuente (24,0 %), seguido de `Matricula_y_Aranceles.docx` y
`Reglamento_Academico_Pregrado.pdf`, con 5 citas cada uno (20,0 %).

### 2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?

| dia | total_preguntas | sin_respuesta | porcentaje_sin_respuesta |
|---|---:|---:|---:|
| 2026-12-15 | 2 | 0 | 0.0 |
| 2026-12-19 | 7 | 5 | 71.4 |
| 2026-12-20 | 22 | 1 | 4.5 |

**Explicación:** el 19 de diciembre quedó sin respuesta el 71,4 % de las
preguntas (5 de 7), mientras que el 15 de diciembre fue el 0,0 % (0 de 2) y el
20 de diciembre bajó al 4,5 % (1 de 22).

### 3. ¿Cuáles preguntas quedaron sin respuesta?

| fecha_hora_colombia | codigo_persona | pregunta | distancia |
|---|---|---|---:|
| 2026-12-19 22:13:06.057947 | anon-01dac189 | ¿Cuánto cuesta el crédito? | |
| 2026-12-19 22:15:40.506677 | anon-64ec6a8b | ¿A qué hora atiende la biblioteca en Popayán? | |
| 2026-12-19 22:15:47.130604 | anon-64ec6a8b | ¿Cómo cancelo una asignatura? | |
| 2026-12-19 22:23:41.355949 | anon-01dac189 | Como se llama rector | 0.665 |
| 2026-12-19 22:23:51.899064 | anon-64ec6a8b | Usted me quiere? | 0.697 |
| 2026-12-20 15:30:03.602145 | anon-01dac189 | B | 0.780 |

**Explicación:** quedaron sin respuesta 6 preguntas: tres consultas válidas
durante las pruebas iniciales (sin distancia registrada), dos preguntas de temas
ajenos y una entrada sin sentido («B»), estas tres últimas rechazadas porque su
distancia superó la distancia máxima.

`Afiche_Puertas_Abiertas_escaneado.pdf` no tiene
  texto y el extractor lo ignora con un aviso; Ori no puede responder preguntas
  que solo estén en ese afiche. El bono opcional de OCR con `gemma3:4b` no está
  implementado.
- **Errores del modelo pequeño:** la pregunta 12 (habilitación) se responde mal
  en ambas configuraciones; la 5 queda parcial por una contradicción; la 7 cita
  el documento equivocado aunque el dato sea correcto. Un modelo de 3 mil
  millones de parámetros también puede equivocarse en cálculos o fechas; por eso
  la respuesta siempre cita la fuente para verificarla.
- **Tablas en PDF:** en PDF las tablas salen una celda por línea y pierden la
  relación entre columnas; las tablas de Word sí se conservan como
  `columna: valor | columna: valor`.
- **Solo Telegram por sondeo:** el bot responde únicamente mientras
  `bot_telegram.py` esté corriendo; no hay webhook ni otros canales.
- **Base de datos caída:** si PostgreSQL no está disponible, el bot sigue
  respondiendo pero no registra la conversación (solo muestra un aviso en
  consola).
- **Umbral dependiente de los documentos:** `DISTANCIA_MAXIMA = 0.62` se
  calibró con estos 7 documentos y este modelo de embeddings; si cambian los
  documentos hay que volver a indexar y revisar el umbral.

## 9 Seguridad y privacidad

- El archivo **`.env` está en `.gitignore` y nunca se sube a GitHub**; contiene
  el token de Telegram y la conexión de PostgreSQL. `.env.example` solo trae
  marcadores.
- Si el token se filtra, en `@BotFather` use `/revoke` para invalidarlo y
  generar uno nuevo.
- Cualquier persona que tenga el enlace de la carpeta de Drive puede leer los
  documentos: solo se indexan documentos públicos y sin datos personales.
- Las conversaciones guardan un código anónimo derivado del chat
  (`codigo_persona`), nunca el nombre, el usuario ni el `chat_id`.
