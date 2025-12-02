# bot.py — super minimal Telegram bot (python-telegram-bot v20+)
import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")  # isi dari BotFather
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")  # optional, isi nanti jika mau terima komplain

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name or "kak"
    await update.message.reply_text(
        f"Halo {name}! Ini bot support Kekondangan. Ketik /menu"
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "/tutorial - link tutorial\n"
        "/aset - link marketing kit\n"
        "/komplain - kirim komplain ke admin\n"
        "/id - cek chat id (gunakan untuk dapetin ADMIN_CHAT_ID)"
    )
    await update.message.reply_text(text)

async def tutorial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Playlist tutorial: https://youtube.com/playlist?...")

async def aset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Canva kit: https://canva.com/....")

# Simple complain: user runs /komplain, bot asks message -> next text forwarded
async def komplain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ketik komplain/pertanyaanmu sekarang. Bot akan meneruskannya ke admin.")
    context.user_data['awaiting_complain'] = True

async def echo_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('awaiting_complain'):
        context.user_data['awaiting_complain'] = False
        user = update.effective_user
        msg = f"📩 Komplain dari @{user.username or user.id} ({user.first_name}):\n\n{update.message.text}"
        admin_id = os.getenv("ADMIN_CHAT_ID")
        if admin_id:
            try:
                await context.bot.send_message(chat_id=int(admin_id), text=msg)
                await update.message.reply_text("Komplain terkirim ke admin. Terima kasih.")
            except Exception as e:
                logger.exception("gagal kirim ke admin")
                await update.message.reply_text("Gagal mengirim ke admin. Komplain dicatat.")
                with open("komplain_log.txt", "a", encoding="utf-8") as f:
                    f.write(msg + "\n\n")
        else:
            with open("komplain_log.txt", "a", encoding="utf-8") as f:
                f.write(msg + "\n\n")
            await update.message.reply_text("ADMIN_CHAT_ID belum diset. Komplain disimpan lokal.")
    else:
        await update.message.reply_text("Gunakan /menu untuk opsi yang tersedia.")

async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"chat_id: {update.effective_chat.id}")

def main():
    token = BOT_TOKEN
    if not token:
        raise RuntimeError("BOT_TOKEN belum diset di environment variables")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("tutorial", tutorial))
    app.add_handler(CommandHandler("aset", aset))
    app.add_handler(CommandHandler("komplain", komplain))
    app.add_handler(CommandHandler("id", id_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_text))

    logger.info("Bot nyala (polling)...")
    app.run_polling()

if __name__ == "__main__":
    main()
