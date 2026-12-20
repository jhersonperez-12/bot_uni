"""Registro anónimo de las conversaciones en PostgreSQL.

Guarda, por cada pregunta hecha al bot: fecha y hora, un código anónimo de la
persona (hash del chat, nunca el nombre ni el usuario de Telegram), la pregunta,
la respuesta, el documento citado, la distancia, si quedó respondida y los
segundos que tardó.

La conexión se lee de DATABASE_URL (en .env). Si la base no está configurada o
falla, el bot sigue respondiendo: solo avisa por consola.
"""
import hashlib
import sys

import psycopg

from config import DATABASE_URL, SAL_ANONIMA

SQL_INSERTAR = """
    INSERT INTO conversaciones
        (codigo_persona, pregunta, respuesta, documento_citado,
         distancia, respondida, segundos)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
"""


def codigo_anonimo(chat_id):
    """Convierte el id del chat en un código corto, estable e irreversible."""
    huella = hashlib.sha256(f"{SAL_ANONIMA}:{chat_id}".encode("utf-8")).hexdigest()
    return f"anon-{huella[:8]}"


def guardar_conversacion(codigo, pregunta, respuesta, documento=None,
                         distancia=None, respondida=False, segundos=0.0):
    """Inserta una conversación. Devuelve True si quedó guardada."""
    if not DATABASE_URL:
        print("[registro] DATABASE_URL no está configurada: no se guardó la conversación.",
              file=sys.stderr)
        return False
    try:
        with psycopg.connect(DATABASE_URL) as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(SQL_INSERTAR, (codigo, pregunta, respuesta, documento,
                                              distancia, respondida, segundos))
            conexion.commit()
        return True
    except Exception as error:   # la base caída no debe tumbar el bot
        print(f"[registro] no se pudo guardar la conversación: {error}", file=sys.stderr)
        return False