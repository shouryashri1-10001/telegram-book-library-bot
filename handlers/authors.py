from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import list_authors, books_by_author
from utils.helpers import home_button, book_buttons

async def show_authors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    authors = await list_authors()
    if not authors:
        text, markup = "👤 No authors yet.", home_button()
    else:
        rows = [[InlineKeyboardButton(f"👤 {name} ({count})", callback_data=f"author:{aid}")] for aid, name, count in authors]
        rows.append([InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")])
        text, markup = "👤 *AUTHORS*\n\nSelect an author:", InlineKeyboardMarkup(rows)

    if update.callback_query:
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")

async def author_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    try:
        author_id = int(query.data.split(":")[1])
    except (ValueError, IndexError):
        await query.edit_message_text("❌ Invalid author.", reply_markup=home_button())
        return
    books = await books_by_author(author_id)
    if not books:
        await query.edit_message_text("No books found.", reply_markup=home_button())
        return
    await query.edit_message_text("📚 *BOOKS BY AUTHOR*\n\nSelect a book:", reply_markup=book_buttons(books), parse_mode="Markdown")

async def author_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # /authors = browse all authors. /author ID = open one author's books.
    if not context.args:
        await show_authors(update, context)
        return
    try:
        aid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Usage: /author AUTHOR_ID")
        return
    books = await books_by_author(aid)
    if not books:
        await update.message.reply_text("No books found.")
        return
    await update.message.reply_text("📚 *BOOKS BY AUTHOR*\n\nSelect a book:", reply_markup=book_buttons(books), parse_mode="Markdown")
