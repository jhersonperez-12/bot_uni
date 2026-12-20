"""Resume una o varias corridas calificadas de evaluacion/corridas/*.csv.

Uso:
    python evaluacion/resumir.py evaluacion/corridas/base.csv evaluacion/corridas/k2.csv

Cuenta, para cada archivo:
  - documento correcto en top-1 y en los fragmentos recuperados (sobre 12)
  - respuestas correctas / parciales / incorrectas (columna `calificacion`, sobre 12)
  - preguntas de otros temas rechazadas (sobre 3)
  - tiempo promedio en segundos (sobre las 15 preguntas)
"""
import csv
import sys
from pathlib import Path


def resumir(ruta):
    with open(ruta, encoding="utf-8-sig") as archivo:
        filas = list(csv.DictReader(archivo))
    answerables = [f for f in filas if f["documento_esperado"] != "ninguno"]
    otros = [f for f in filas if f["documento_esperado"] == "ninguno"]
    sin_calificar = [f["n"] for f in answerables if not f["calificacion"].strip()]

    top1 = sum(f["documento_top1"] == f["documento_esperado"] for f in answerables)
    en_fuentes = sum(f["documento_esperado"] in f["documentos_recuperados"].split(";")
                     for f in answerables)
    etiquetas = [f["calificacion"].strip().lower() for f in answerables]
    correctas = etiquetas.count("correcta")
    parciales = etiquetas.count("parcial")
    incorrectas = etiquetas.count("incorrecta")
    rechazos = sum(str(f["respondida"]).strip().lower() != "true" for f in otros)
    promedio = sum(float(f["segundos"]) for f in filas) / len(filas)

    return {
        "nombre": Path(ruta).stem,
        "top1": top1,
        "en_fuentes": en_fuentes,
        "answerables": len(answerables),
        "correctas": correctas,
        "parciales": parciales,
        "incorrectas": incorrectas,
        "sin_calificar": sin_calificar,
        "rechazos": rechazos,
        "otros": len(otros),
        "promedio": promedio,
    }


def main():
    rutas = sys.argv[1:] or sorted(str(p) for p in Path("evaluacion/corridas").glob("*.csv"))
    for ruta in rutas:
        r = resumir(ruta)
        print(f"{r['nombre']}: documento top-1 {r['top1']}/{r['answerables']} · "
              f"en fuentes {r['en_fuentes']}/{r['answerables']} · "
              f"correctas {r['correctas']} · parciales {r['parciales']} · "
              f"incorrectas {r['incorrectas']} · "
              f"rechazos {r['rechazos']}/{r['otros']} · "
              f"promedio {r['promedio']:.2f} s")
        if r["sin_calificar"]:
            print(f"  (faltan por calificar: {', '.join(r['sin_calificar'])})")


if __name__ == "__main__":
    main()
