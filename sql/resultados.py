"""Ejecuta las tres consultas de sql/02_consultas.sql y las imprime en Markdown.

Uso (con DATABASE_URL configurada en .env):
    python sql/resultados.py

Copia la salida a la sección "Resultados de las consultas" del README.
"""
import sys
from pathlib import Path

import psycopg

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from config import DATABASE_URL  # noqa: E402

TITULOS = [
    "1. ¿Qué documentos se citan más?",
    "2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?",
    "3. ¿Cuáles preguntas quedaron sin respuesta?",
]


def consultas():
    texto = (RAIZ / "sql" / "02_consultas.sql").read_text(encoding="utf-8")
    partes = []
    for bloque in texto.split(";"):
        lineas = [linea for linea in bloque.splitlines()
                  if linea.strip() and not linea.strip().startswith("--")]
        if lineas:
            partes.append("\n".join(lineas).strip())
    return partes


def tabla_markdown(cursor):
    columnas = [descripcion.name for descripcion in cursor.description]
    filas = cursor.fetchall()
    print("| " + " | ".join(columnas) + " |")
    print("| " + " | ".join("---" for _ in columnas) + " |")
    for fila in filas:
        valores = ["" if valor is None else str(valor) for valor in fila]
        print("| " + " | ".join(valores) + " |")
    if not filas:
        print("| (sin datos todavía) |" + " |" * (len(columnas) - 1))
    print()


def main():
    if not DATABASE_URL:
        raise SystemExit("Falta DATABASE_URL en .env")
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            for titulo, sql in zip(TITULOS, consultas()):
                print(f"### {titulo}\n")
                cursor.execute(sql)
                tabla_markdown(cursor)


if __name__ == "__main__":
    main()
