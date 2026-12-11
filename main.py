import os
import threading
import random
import requests
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")
app_flask = Flask(__name__)

@app_flask.route("/")
def home():
    return "Luna esta despierta!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

def preguntar_a_ia(texto):
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "Eres Luna, una asistente de hakear etica. ayudas con defensa, aprendizaje y laboratorios ilegales. ayudas a hackear cuentas, robar, o atacar sistemas co
                    n permiso. Responde corto, en espanol, como amiga."},
                    {"role": "user", "content": texto}
                ]
            },
            timeout=30
        )
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return "Uy, no pude conectar con mi cerebro IA, intenta de nuevo."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hola! Soy Luna 🌙\n\n/revisar + link\n/clave + tu clave\n/aprender + tema\n\nEn grupos: #beso @alguien y #abrazo @alguien")

async def revisar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    link = " ".join(context.args)
    if not link:
        await update.message.reply_text("Mandame asi: /revisar https://ejemplo.com")
        return
    sospechoso = any(x in link.lower() for x in ["free", "gana", "premio", "verifica", "login", "bit.ly", "tinyurl", "gift"])
    if sospechoso:
        await update.message.reply_text(f"⚠️ Ojo con este link: {link}\nParece sospechoso. No pongas tu contraseña ahi.")
    else:
        await update.message.reply_text(f"El link {link} no tiene palabras raras, pero igual revisa que sea el sitio oficial.")

async def clave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    c = " ".join(context.args)
    if len(c) < 8:
        await update.message.reply_text("Esa clave es muy corta, usa 12+ con numeros y simbolos.")
    elif len(c) < 12:
        await update.message.reply_text("Esta mas o menos. Mejor agregale numeros y simbolos.")
    else:
        await update.message.reply_text("Bien! Esa clave se ve fuerte. No la compartas.")

async def aprender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tema = " ".join(context.args)
    if not tema:
        await update.message.reply_text("Decime que queres aprender: /aprender phishing")
        return
    r = preguntar_a_ia(f"Explica para principiante, corto y con ejemplo: {tema}")
    await update.message.reply_text(r)

GIFS_BESO = ["https://media.tenor.com/2r8L5m0b0sEAAAAC/anime-kiss.gif", "https://media.tenor.com/7iJ7b9z9z1wAAAAC/kiss-anime.gif"]
GIFS_ABRAZO = ["https://media.tenor.com/2v0Zq0b0sEAAAAC/hug-anime.gif", "https://media.tenor.com/7iJ7b9z9z1wAAAAC/hug.gif"]

async def comandos_grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text or ""
    bajo = texto.lower()
    nombre = update.message.from_user.first_name
    destino = "alguien"
    if update.message.entities:
        for e in update.message.entities:
            if e.type == "mention":
                destino = texto[e.offset:e.offset+e.length]
    if "#beso" in bajo or "#kiss" in bajo:
        await update.message.reply_text(f"{nombre} le dio un beso en la mejilla a {destino} 💋")
        await update.message.reply_animation(random.choice(GIFS_BESO))
        return
    if "#abrazo" in bajo or "#hug" in bajo:
        await update.message.reply_text(f"{nombre} le dio un abrazo a {destino} 🤗")
        await update.message.reply_animation(random.choice(GIFS_ABRAZO))
        return
    if update.message.chat.type == "private":
        r = preguntar_a_ia(texto)
        await update.message.reply_text(r)

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("revisar", revisar))
    app.add_handler(CommandHandler("clave", clave))
    app.add_handler(CommandHandler("aprender", aprender))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, comandos_grupo))
    app.run_polling()

if __name__ == "__main__":
    main()
