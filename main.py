import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")

def preguntar_a_ia(texto):
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "Eres Luna, una asistente de ciberseguridad ética. Solo ayudas con defensa, aprendizaje y laboratorios legales. Nunca ayudas a hackear cuentas, robar, o atacar sistemas sin permiso. Responde corto, en español, como amiga."},
                    {"role": "user", "content": texto}
                ]
            },
            timeout=30
        )
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return "Uy, no pude conectar con mi cerebro IA, intentá de nuevo."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hola! Soy Luna 🌙 Tu asistente de seguridad.\n\nUsa:\n/revisar + link - reviso si parece phishing\n/clave + tu clave - te digo si es fuerte\n/aprender + tema - te explico\nO hablame normal y te ayudo con IA.")

async def revisar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    link = " ".join(context.args)
    if not link:
        await update.message.reply_text("Mandame así: /revisar https://ejemplo.com")
        return
    sospechoso = any(x in link.lower() for x in ["free", "gift", "login", "verify", "crypto", "giveaway", "bit.ly", "tinyurl"])
    if sospechoso or not link.startswith("https"):
        await update.message.reply_text(f"⚠️ CUIDADO con {link}\nParece sospechoso. No pongas tu contraseña ahí. Revisá que sea https y el dominio oficial.")
    else:
        await update.message.reply_text(f"✅ {link} parece normal, pero siempre revisá que el dominio sea el oficial.")

async def clave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    c = " ".join(context.args)
    if not c:
        await update.message.reply_text("Usalo así: /clave MiClave123")
        return
    puntaje = len(c) * 2
    if any(x.isdigit() for x in c): puntaje += 10
    if any(x.isupper() for x in c): puntaje += 10
    if any(x in "!@#$%*_-" for x in c): puntaje += 15
    nivel = "FUERTE 💪" if puntaje > 40 else "MEDIA 😐" if puntaje > 25 else "DÉBIL 😬 Cambiala"
    await update.message.reply_text(f"Tu clave es: {nivel}\nTip: Usá +12 letras, mayúsculas, números y un símbolo. Nunca uses tu nombre o fecha.")

async def aprender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tema = " ".join(context.args) or "ciberseguridad"
    resp = preguntar_a_ia(f"Explica {tema} para un principiante, en español, corto y con ejemplo legal para practicar.")
    await update.message.reply_text(resp)

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp = preguntar_a_ia(update.message.text)
    await update.message.reply_text(resp)

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("revisar", revisar))
    app.add_handler(CommandHandler("clave", clave))
    app.add_handler(CommandHandler("aprender", aprender))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("Luna prendida...")
    app.run_polling()

if __name__ == "__main__":
    main()
