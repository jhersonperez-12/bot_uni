"""Corre las 15 preguntas de prueba contra el asistente y guarda los resultados.

Uso:
    python evaluacion/evaluar.py --nombre base
    python evaluacion/evaluar.py --nombre k2 --n-resultados 2 --distancia 0.62

Cada fila del CSV de salida guarda la respuesta obtenida, las fuentes, el
documento más cercano (top-1), el tiempo y la distancia. La columna
`calificacion` se deja vacía para marcarla después (correcta, parcial o
incorrecta) revisando la respuesta contra la respuesta esperada.
"""
import argparse
import csv
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from config import DISTANCIA_MAXIMA, FRAGMENTOS_A_RECUPERAR, MODELO_LLM  # noqa: E402
from rag.responder import responder_con_detalle  # noqa: E402

COLUMNAS = [
    "n", "pregunta", "respuesta_esperada", "documento_esperado",
    "respondida", "documento_citado", "documento_top1", "documentos_recuperados",
    "distancia", "segundos", "respuesta", "fuentes", "calificacion",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nombre", default="base")
    parser.add_argument("--csv", default=str(RAIZ / "evaluacion" / "preguntas_prueba.csv"))
    parser.add_argument("--salida", default=str(RAIZ / "evaluacion" / "corridas"))
    parser.add_argument("--n-resultados", type=int, default=FRAGMENTOS_A_RECUPERAR)
    parser.add_argument("--distancia", type=float, default=DISTANCIA_MAXIMA)
    parser.add_argument("--modelo", default=MODELO_LLM)
    args = parser.parse_args()

    with open(args.csv, encoding="utf-8") as archivo:
        preguntas = list(csv.DictReader(archivo))

    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / f"{args.nombre}.csv"

    print(f"Configuración '{args.nombre}': modelo={args.modelo} · "
          f"fragmentos={args.n_resultados} · distancia_máxima={args.distancia}")
    filas = []
    for n, item in enumerate(preguntas, start=1):
        inicio = time.perf_counter()
        detalle = responder_con_detalle(
            item["pregunta"], modelo=args.modelo,
            distancia_maxima=args.distancia, n_resultados=args.n_resultados,
        )
        recuperados = detalle["documentos_recuperados"]
        fila = {
            "n": n,
            "pregunta": item["pregunta"],
            "respuesta_esperada": item["respuesta_esperada"],
            "documento_esperado": item["documento_esperado"],
            "respondida": detalle["respondida"],
            "documento_citado": detalle["documento"] or "",
            "documento_top1": recuperados[0] if recuperados else "",
            "documentos_recuperados": ";".join(recuperados),
            "distancia": detalle["distancia"],
            "segundos": detalle["segundos"],
            "respuesta": detalle["respuesta"],
            "fuentes": ";".join(detalle["fuentes"]),
            "calificacion": "",
        }
        filas.append(fila)
        print(f"{n:2d}/15  respondida={str(detalle['respondida']):5s}  "
              f"d={detalle['distancia']}  t={detalle['segundos']}s  "
              f"top1={fila['documento_top1']}")

    with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(filas)

    # Resumen automático de lo que no depende de juicio humano.
    answerables = [f for f in filas if f["documento_esperado"] != "ninguno"]
    otros = [f for f in filas if f["documento_esperado"] == "ninguno"]
    top1 = sum(f["documento_top1"] == f["documento_esperado"] for f in answerables)
    en_fuentes = sum(f["documento_esperado"] in f["documentos_recuperados"].split(";")
                     for f in answerables)
    rechazos = sum(not f["respondida"] for f in otros)
    promedio = sum(f["segundos"] for f in filas) / len(filas)
    print(f"\nResultados en {ruta}")
    print(f"  Documento correcto en top-1: {top1}/{len(answerables)}")
    print(f"  Documento correcto en top-{args.n_resultados}: {en_fuentes}/{len(answerables)}")
    print(f"  Preguntas de otros temas rechazadas: {rechazos}/{len(otros)}")
    print(f"  Tiempo promedio: {promedio:.2f} s")


if __name__ == "__main__":
    main()
