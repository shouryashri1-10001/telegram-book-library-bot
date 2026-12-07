from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import set_role, upsert_user, delete_book, get_book
from utils.permissions import is_owner
from utils.helpers import home_button

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await is_owner(query.from_user.id):
        await query.edit_message_text("❌ Owner access only.", reply_markup=home_button())
        return
    await query.edit_message_text(
        "⚙️ *OWNER PANEL*\n\n"
        "🛡️ Add contributor:\n`/addcontributor TELEGRAM_ID`\n\n"
        "👤 Remove contributor:\n`/removecontributor TELEGRAM_ID`\n\n"
        "🗑️ Remove book:\n`/removebook BOOK_ID`\n\n"
        "Use `/myid` to see a Telegram ID.",
        reply_markup=home_button(),
        parse_mode="Markdown"
    )

async def add_contributor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Owner access only.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /addcontributor TELEGRAM_ID")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Telegram ID must be numeric.")
        return
    await upsert_user(target, f"Contributor {target}", None, "contributor")
    await update.message.reply_text(f"🛡️ Contributor added: `{target}`", parse_mode="Markdown")

async def remove_contributor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Owner access only.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /removecontributor TELEGRAM_ID")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Telegram ID must be numeric.")
        return
    await set_role(target, "user")
    await update.message.reply_text(f"👤 Contributor removed: `{target}`", parse_mode="Markdown")

async def remove_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Owner access only.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /removebook BOOK_ID")
        return
    try:
        book_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Book ID must be numeric.")
        return
    book = await get_book(book_id)
    if not book:
        await update.message.reply_text("❌ Book not found.")
        return
    await delete_book(book_id)
    await update.message.reply_text(f"🗑️ Removed: {book[1]}")

async def help_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "ℹ️ *HELP*\n\n"
        "🔎 Search: search by book title or author.\n"
        "👤 Authors: choose an author and then a book.\n"
        "📖 All Books: browse the library.\n"
        "🕐 Recently Added: latest books first.\n"
        "📥 Download: open a book and choose a language/version/volume.\n\n"
        "Only the owner and contributors can upload files.",
        reply_markup=home_button(),
        parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *HELP*\n\n"
        "🔎 `/search BOOK` — search by title or author.\n"
        "👤 `/authors` — browse authors.\n"
        "📖 `/books` — browse all books.\n"
        "🕐 `/recent` — recently added books.\n"
        "📚 `/book ID` — open a book and its editions.\n"
        "🏠 `/library` — open the group library menu.\n\n"
        "Normal group messages are ignored. Upload books from the bot's private chat.",
        parse_mode="Markdown"
    )
