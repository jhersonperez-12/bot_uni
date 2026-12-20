"""Paso 5. Responder: buscar los fragmentos y pedirle al modelo que redacte.

Esto es el RAG (Retrieval-Augmented Generation, generación aumentada por
recuperación): el modelo no responde "de memoria", responde leyendo los
fragmentos que encontró la búsqueda.

Este archivo no sabe nada de Telegram ni de WhatsApp: recibe una pregunta y
devuelve una respuesta. Por eso el mismo núcleo sirve para cualquier canal.

Prueba:  python -m rag.responder "¿Hasta cuándo puedo cancelar una asignatura?"
"""
import sys
import time

import ollama

from config import DISTANCIA_MAXIMA, FRAGMENTOS_A_RECUPERAR, MODELO_LLM
from rag.base_vectorial import buscar

INSTRUCCIONES = """Eres Ori, el asistente virtual de la Universidad Uni-Tech, una universidad colombiana.
Atiendes a estudiantes por chat: responde en español, con tono amable, en un máximo de cinco frases.
Responde SOLO con la información del CONTEXTO. No inventes aranceles, fechas, requisitos ni horarios.
Si el CONTEXTO no trae la respuesta, dilo con franqueza e invita a escribir a atencion@unitech.example."""

SIN_INFORMACION = ("No encuentro esa información en los documentos de la Universidad Uni-Tech. "
                   "Puede escribirnos a atencion@unitech.example y con gusto le ayudamos.")


def armar_contexto(fragmentos):
    """Une los fragmentos encontrados en un solo texto para el modelo."""
    return "\n\n".join(f["texto"] for f in fragmentos)


def responder_con_detalle(pregunta, modelo=MODELO_LLM,
                          distancia_maxima=DISTANCIA_MAXIMA,
                          n_resultados=FRAGMENTOS_A_RECUPERAR):
    """Responde y devuelve además los datos que se registran y evalúan.

    Claves del diccionario:
      respuesta, fuentes, documento (documento citado o None), distancia (la del
      fragmento más cercano), respondida (True si salió de los documentos),
      segundos (tiempo total), documentos_recuperados (en orden de cercanía).
    """
    inicio = time.perf_counter()
    fragmentos = buscar(pregunta, k=n_resultados)                  # R: recuperar
    distancia = round(fragmentos[0]["distancia"], 4) if fragmentos else None

    documentos_recuperados = []
    for f in fragmentos:
        if f["documento"] not in documentos_recuperados:
            documentos_recuperados.append(f["documento"])

    if not fragmentos or fragmentos[0]["distancia"] > distancia_maxima:
        # Nada se parece lo suficiente a la pregunta: no se le pregunta al modelo.
        return {
            "respuesta": SIN_INFORMACION,
            "fuentes": [],
            "documento": None,
            "distancia": distancia,
            "respondida": False,
            "segundos": round(time.perf_counter() - inicio, 2),
            "documentos_recuperados": documentos_recuperados,
        }

    mensajes = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": f"CONTEXTO:\n{armar_contexto(fragmentos)}\n\n"
                                    f"PREGUNTA DEL ESTUDIANTE: {pregunta}"},   # A: aumentar
    ]
    salida = ollama.chat(model=modelo, messages=mensajes,
                         options={"temperature": 0.2}, think=False)  # G: generar
    fuentes = []
    for f in fragmentos:                                           # documentos usados, sin repetir
        fuente = f"{f['documento']} ({f['ubicacion']})"
        if fuente not in fuentes:
            fuentes.append(fuente)

    return {
        "respuesta": salida.message.content.strip(),
        "fuentes": fuentes,
        "documento": fuentes[0].split(" (")[0],
        "distancia": distancia,
        "respondida": True,
        "segundos": round(time.perf_counter() - inicio, 2),
        "documentos_recuperados": documentos_recuperados,
    }


def responder(pregunta, modelo=MODELO_LLM):
    """Devuelve (respuesta, fuentes) para una pregunta del estudiante."""
    detalle = responder_con_detalle(pregunta, modelo=modelo)
    return detalle["respuesta"], detalle["fuentes"]


if __name__ == "__main__":
    pregunta = sys.argv[1] if len(sys.argv) > 1 else "¿Hasta cuándo puedo cancelar una asignatura?"
    detalle = responder_con_detalle(pregunta)
    print(f"\nEstudiante: {pregunta}\n\nOri: {detalle['respuesta']}\n")
    print(f"Distancia: {detalle['distancia']} · Respondida: {detalle['respondida']} · "
          f"Tiempo: {detalle['segundos']} s")
    print("Fuentes consultadas:")
    for fuente in detalle["fuentes"] or ["ninguna: la pregunta no se parece a ningún documento"]:
        print(f"  - {fuente}")