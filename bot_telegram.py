"""Paso 6. El canal: un bot de Telegram que usa el núcleo RAG.

Antes de correrlo:
  1. En Telegram, abra un chat con @BotFather, envíe /newbot y siga las instrucciones.
  2. Copie el token que le entrega y péguelo en el archivo .env  (TELEGRAM_TOKEN=...).
  3. Cargue la base vectorial:  python indexar.py
Luego:
    python bot_telegram.py
El bot responde mientras este programa esté abierto (Ctrl+C lo detiene).
"""
import asyncio
import re
import unicodedata

from telegram import ReplyKeyboardMarkup, Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from config import TELEGRAM_TOKEN
from rag.registro import codigo_anonimo, guardar_conversacion
from rag.responder import responder_con_detalle

BIENVENIDA = ("¡Hola! Soy Ori 🎓, el asistente virtual de la Universidad Uni-Tech.\n\n"
              "Pregúnteme por campus y horarios, matrícula y aranceles, becas, "
              "trámites académicos o reglamentos. Escriba su pregunta o toque un botón.\n\n"
              "Para mejorar el servicio, las preguntas y respuestas quedan registradas "
              "de forma anónima.")

BOTONES = ReplyKeyboardMarkup([
    ["¿A qué hora atiende la biblioteca en Popayán?", "¿Cuánto cuesta el crédito?"],
    ["¿Cómo cancelo una asignatura?", "¿Cómo funciona el Programa Puntos Uni-Tech?"],
    ["¿Cómo pido un certificado de estudios?"],
], resize_keyboard=True)

# Palabras de cortesía. Un mensaje que solo tiene estas no es una pregunta.
CORTESIA = set("hola holi hey saludos buenas buenos buen dia dias tarde tardes noche noches "
               "que tal como estas esta usted muy bien ori profe profesor profesora ok vale "
               "listo perfecto genial gracias muchas mil amable chao adios hasta luego pronto".split())


def contestar_cortesia(texto):
    """Contesta un saludo, un gracias o una despedida. Si es una pregunta, devuelve None."""
    texto = unicodedata.normalize("NFD", texto.lower())   # separa las tildes de las letras
    texto = texto.encode("ascii", "ignore").decode()      # y las quita: "días" queda "dias"
    palabras = set(re.findall(r"[a-z]+", texto))          # deja solo las palabras
    if palabras - CORTESIA:                               # sobra alguna palabra: es una pregunta
        return None
    if "gracias" in palabras:
        return "¡Con gusto! 😊 Si tiene otra pregunta, aquí estoy."
    if palabras & {"chao", "adios", "luego"}:
        return "¡Hasta pronto! Gracias por escribir a la Universidad Uni-Tech."
    return BIENVENIDA


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde al comando /start con la bienvenida y los botones."""
    await update.message.reply_text(BIENVENIDA, reply_markup=BOTONES)


async def mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde cualquier mensaje de texto: la cortesía directo y las preguntas con el RAG."""
    pregunta = update.message.text
    saludo = contestar_cortesia(pregunta)
    if saludo:                                                          # un saludo no se busca en los documentos
        await update.message.reply_text(saludo, reply_markup=BOTONES)
        return
    await update.message.chat.send_action(ChatAction.TYPING)           # muestra "escribiendo..."
    detalle = await asyncio.to_thread(responder_con_detalle, pregunta) # el RAG corre sin bloquear el bot
    respuesta = detalle["respuesta"]
    if detalle["fuentes"]:                                             # cita el documento más relevante
        respuesta += f"\n\n📄 Fuente: {detalle['fuentes'][0].split(' (')[0]}"
    await update.message.reply_text(respuesta, reply_markup=BOTONES)
    await asyncio.to_thread(                                            # guarda sin datos personales
        guardar_conversacion,
        codigo=codigo_anonimo(update.effective_chat.id),
        pregunta=pregunta,
        respuesta=respuesta,
        documento=detalle["documento"],
        distancia=detalle["distancia"],
        respondida=detalle["respondida"],
        segundos=detalle["segundos"],
    )


def main():
    if not TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_TOKEN en el archivo .env (ver README).")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", inicio))                          # /start
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje))  # todo lo demás
    print("Ori está en línea en Telegram. Ctrl+C para detenerlo.")
    app.run_polling()                                                          # pregunta a Telegram si hay mensajes nuevos


if __name__ == "__main__":
    main()