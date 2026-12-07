from telegram import Update
from telegram.ext import ContextTypes
from database import all_books, recent_books
from utils.helpers import home_button, book_buttons


def _is_callback(update):
    return bool(update.callback_query)


async def show_all_books(update: Update, context: ContextTypes.DEFAULT_TYPE):
    books = await all_books()
    markup = book_buttons(books) if books else home_button()
    text = "📖 *ALL BOOKS*\n\nSelect a book:" if books else "📖 No books yet."

    if _is_callback(update):
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")


async def show_recent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    books = await recent_books()
    markup = book_buttons(books) if books else home_button()
    text = "🕐 *RECENTLY ADDED*\n\nSelect a book:" if books else "🕐 No books yet."

    if _is_callback(update):
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")


async def book_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /book BOOK_ID")
        return
    try:
        book_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Book ID must be numeric.")
        return

    from database import get_book, get_book_editions
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    book = await get_book(book_id)
    if not book:
        await update.message.reply_text("❌ Book not found.")
        return
    _, title, author, description, created_at = book
    editions = await get_book_editions(book_id)
    text = f"📖 *{title}*\n\n✍️ Author: {author}\n🕐 Added: {created_at}\n"
    if description:
        text += f"\n📝 {description}\n"
    rows = []
    for edition_id, language, version, volume, file_id, file_name, _ in editions:
        rows.append([InlineKeyboardButton(
            f"📥 {language} • {version} • Vol {volume}",
            callback_data=f"download:{edition_id}"
        )])
    if not editions:
        text += "\n⚠️ *No file/edition has been added yet.*"
    await update.message.reply_text(
        text, reply_markup=InlineKeyboardMarkup(rows) if rows else home_button(), parse_mode="Markdown"
    )
