from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database import search_books, get_book, get_book_editions, get_edition
from utils.helpers import home_button, book_buttons

SEARCH_TEXT = 1

async def search_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if update.effective_chat and update.effective_chat.type in ("group", "supergroup"):
        await query.message.reply_text(
            "🔎 In groups, use `/search BOOK NAME` so normal group messages stay ignored.",
            parse_mode="Markdown"
        )
        return ConversationHandler.END
    await query.edit_message_text(
        "🔎 *SEARCH BOOK*\n\nSend the book name or author name.\n\n"
        "Example: `The Alchemist`",
        parse_mode="Markdown",
        reply_markup=home_button()
    )
    return SEARCH_TEXT

async def search_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    results = await search_books(update.message.text)
    if not results:
        await update.message.reply_text(
            "❌ No books found.\n\nTry another title or author.",
            reply_markup=home_button()
        )
        return SEARCH_TEXT

    await update.message.reply_text(
        f"🔎 Found {len(results)} result(s). Select a book:",
        reply_markup=book_buttons(results)
    )
    return -1

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /search BOOK_OR_AUTHOR")
        return
    results = await search_books(" ".join(context.args))
    if not results:
        await update.message.reply_text("❌ No matching books found.")
        return
    await update.message.reply_text(
        "🔎 Select a book:",
        reply_markup=book_buttons(results)
    )

async def show_book_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    try:
        book_id = int(query.data.split(":")[1])
    except (ValueError, IndexError):
        await query.edit_message_text("❌ Invalid book.", reply_markup=home_button())
        return

    book = await get_book(book_id)
    editions = await get_book_editions(book_id)
    if not book:
        await query.edit_message_text("❌ Book not found.", reply_markup=home_button())
        return

    _, title, author, description, created_at = book
    text = f"📖 *{title}*\n\n✍️ Author: {author}\n🕐 Added: {created_at}\n"
    if description:
        text += f"\n📝 {description}\n"

    rows = []
    if not editions:
        text += "\n⚠️ *No file/edition has been added yet.*"
    else:
        text += "\n🌐 *Available versions:*\n"
        for edition_id, language, version, volume, file_id, file_name, _ in editions:
            text += f"\n• {language} | {version} | Volume {volume}"
            if file_name:
                text += f" | `{file_name}`"
            rows.append([InlineKeyboardButton(
                f"📥 {language} • {version} • Vol {volume}",
                callback_data=f"download:{edition_id}"
            )])

    rows.append([InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")])
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(rows),
        parse_mode="Markdown"
    )

async def download_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("Sending file...")
    try:
        edition_id = int(query.data.split(":")[1])
    except (ValueError, IndexError):
        await query.message.reply_text("❌ Invalid file.")
        return

    edition = await get_edition(edition_id)
    if not edition:
        await query.message.reply_text("❌ File not found.")
        return

    _, _, language, version, volume, file_id, file_name = edition
    if not file_id:
        await query.message.reply_text("❌ This edition has no stored file.")
        return

    await context.bot.send_document(
        chat_id=query.from_user.id,
        document=file_id,
        caption=f"📖 {file_name or 'Book'}\n🌐 {language}\n🧩 {version}\n📚 Volume: {volume}"
    )

async def search_back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "🔎 Search with `/search book name` or press Search from the main menu.",
        reply_markup=home_button(),
        parse_mode="Markdown"
    )
