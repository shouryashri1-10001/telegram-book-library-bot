from telegram import Update
from telegram.ext import ContextTypes
from utils.permissions import register_user
from utils.helpers import main_menu

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    role = await register_user(update.effective_user)
    await update.message.reply_text(
        "📚 *BOOK LIBRARY*\n\nChoose an option below.",
        reply_markup=main_menu(role),
        parse_mode="Markdown"
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🆔 Your Telegram ID is:\n`{update.effective_user.id}`",
        parse_mode="Markdown"
    )
