from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database import find_or_create_book, add_or_replace_edition, get_book, get_book_editions
from utils.permissions import can_upload

TITLE, AUTHOR, DESCRIPTION, LANGUAGE, VERSION, VOLUME, FILE = range(7)

async def start_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat and update.effective_chat.type in ("group", "supergroup"):
        await update.callback_query.answer("Add books from the bot private chat.", show_alert=True)
        return ConversationHandler.END
    if not await can_upload(update.effective_user.id):
        await update.callback_query.answer("❌ You don't have permission to add books.", show_alert=True)
        return ConversationHandler.END

    await update.callback_query.answer()
    context.user_data.clear()
    await update.callback_query.message.reply_text(
        "➕ *ADD BOOK*\n\nSend the book name.",
        parse_mode="Markdown"
    )
    return TITLE

async def title_step(update, context):
    context.user_data["title"] = update.message.text.strip()
    await update.message.reply_text("✍️ Send the author name.")
    return AUTHOR

async def author_step(update, context):
    context.user_data["author"] = update.message.text.strip()
    await update.message.reply_text("📝 Send a description, or type `skip`.", parse_mode="Markdown")
    return DESCRIPTION

async def description_step(update, context):
    value = update.message.text.strip()
    context.user_data["description"] = None if value.lower() == "skip" else value
    await update.message.reply_text("🌐 Send the language.\nExample: English")
    return LANGUAGE

async def language_step(update, context):
    context.user_data["language"] = update.message.text.strip()
    await update.message.reply_text("🧩 Send the version.\nExample: Original, Revised, Translation")
    return VERSION

async def version_step(update, context):
    context.user_data["version"] = update.message.text.strip()
    await update.message.reply_text("📚 Send the volume.\nExample: 1, 2, 3, or Complete")
    return VOLUME

async def volume_step(update, context):
    context.user_data["volume"] = update.message.text.strip()
    await update.message.reply_text(
        "📎 Now send the book as a Telegram *Document/File*.\n"
        "Do not send it as a photo.",
        parse_mode="Markdown"
    )
    return FILE

async def file_step(update, context):
    if not await can_upload(update.effective_user.id):
        await update.message.reply_text("❌ You don't have upload permission.")
        context.user_data.clear()
        return ConversationHandler.END

    if not update.message.document:
        await update.message.reply_text("❌ Please send the book as a Document/File.")
        return FILE

    d = update.message.document
    title = context.user_data["title"]
    author = context.user_data["author"]
    description = context.user_data["description"]
    language = context.user_data["language"]
    version = context.user_data["version"]
    volume = context.user_data["volume"]

    # The book is created/found only as part of a successful file upload.
    book_id, saved_title, was_created = await find_or_create_book(title, author, description)

    await add_or_replace_edition(
        book_id, language, version, volume,
        d.file_id, d.file_name or "book", update.effective_user.id
    )

    editions = await get_book_editions(book_id)
    context.user_data.clear()

    await update.message.reply_text(
        "✅ *BOOK SAVED SUCCESSFULLY*\n\n"
        f"📖 {saved_title}\n"
        f"✍️ {author}\n"
        f"🌐 {language}\n"
        f"🧩 {version}\n"
        f"📚 Volume: {volume}\n"
        f"📎 {d.file_name or 'Book file'}\n\n"
        f"📚 Total editions/volumes for this book: {len(editions)}\n\n"
        "🔎 The file will now appear when this book is searched.",
        parse_mode="Markdown"
    )
    return ConversationHandler.END

async def cancel_upload(update, context):
    context.user_data.clear()
    await update.message.reply_text("❌ Add Book cancelled.")
    return ConversationHandler.END
