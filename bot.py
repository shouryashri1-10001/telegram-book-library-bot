import logging
from telegram import Update, BotCommand, BotCommandScopeAllPrivateChats, BotCommandScopeAllGroupChats
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ConversationHandler, MessageHandler, ContextTypes, filters
)

from config import BOT_TOKEN, OWNER_ID, LOG_PATH
from database import init_db
from handlers.start import start, myid
from handlers.search import search_button, search_text, search_command, show_book_callback, download_callback, SEARCH_TEXT
from handlers.authors import show_authors, author_callback, author_command
from handlers.books import show_all_books, show_recent, book_command
from handlers.upload import (
    start_upload, title_step, author_step, description_step, language_step,
    version_step, volume_step, file_step, cancel_upload,
    TITLE, AUTHOR, DESCRIPTION, LANGUAGE, VERSION, VOLUME, FILE
)
from handlers.admin import admin_panel, add_contributor, remove_contributor, remove_book, help_button, help_command
from utils.permissions import register_user

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()]
)
logger = logging.getLogger("book_library")

PRIVATE = filters.ChatType.PRIVATE
GROUP = filters.ChatType.GROUPS

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    role = await register_user(query.from_user)
    from utils.helpers import main_menu
    await query.edit_message_text(
        "📚 *BOOK LIBRARY*\n\nChoose an option:",
        reply_markup=main_menu(role),
        parse_mode="Markdown"
    )

async def post_init(application):
    await init_db()
    private_commands = [
        BotCommand("start", "Open Book Library"),
        BotCommand("search", "Search for a book or author"),
        BotCommand("authors", "Browse authors"),
        BotCommand("books", "Browse all books"),
        BotCommand("recent", "Recently added books"),
        BotCommand("book", "Open a book by ID"),
        BotCommand("library", "Open the group library menu"),
        BotCommand("myid", "Show your Telegram ID"),
        BotCommand("help", "Show help"),
    ]
    group_commands = [
        BotCommand("library", "Open the group library menu"),
        BotCommand("search", "Search for a book or author"),
        BotCommand("authors", "Browse authors"),
        BotCommand("books", "Browse all books"),
        BotCommand("recent", "Recently added books"),
        BotCommand("book", "Open a book by ID"),
        BotCommand("myid", "Show your Telegram ID"),
        BotCommand("help", "Show help"),
    ]
    await application.bot.set_my_commands(private_commands, scope=BotCommandScopeAllPrivateChats())
    await application.bot.set_my_commands(group_commands, scope=BotCommandScopeAllGroupChats())
    logger.info("Database initialized and command menu registered")

async def group_library(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in ("group", "supergroup"):
        await start(update, context)
        return
    role = await register_user(update.effective_user)
    from utils.helpers import group_menu_markup
    await update.message.reply_text(
        "📚 *BOOK LIBRARY — GROUP MODE*\n\n"
        "Use the buttons below or commands such as `/search BOOK`.\n"
        "Normal group messages are ignored by the bot.",
        reply_markup=group_menu_markup(role),
        parse_mode="Markdown"
    )

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing. Put it in .env.")
    if not OWNER_ID:
        raise RuntimeError("OWNER_ID is missing. Put your numeric Telegram ID in .env.")

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    # Search/upload conversations are private-chat workflows. This prevents
    # ordinary group messages from being consumed after a button is pressed.
    search_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(search_button, pattern="^search$")],
        states={
            SEARCH_TEXT: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, search_text)]
        },
        fallbacks=[CommandHandler("cancel", cancel_upload, filters=PRIVATE)],
        allow_reentry=True
    )

    upload_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_upload, pattern="^add_book$")],
        states={
            TITLE: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, title_step)],
            AUTHOR: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, author_step)],
            DESCRIPTION: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, description_step)],
            LANGUAGE: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, language_step)],
            VERSION: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, version_step)],
            VOLUME: [MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, volume_step)],
            FILE: [MessageHandler(PRIVATE & filters.Document.ALL, file_step)],
        },
        fallbacks=[CommandHandler("cancel", cancel_upload, filters=PRIVATE)],
        allow_reentry=True
    )

    # Commands are the only message-based group entry points.
    app.add_handler(CommandHandler("start", start, filters=PRIVATE))
    app.add_handler(CommandHandler("library", group_library, filters=GROUP))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("search", search_command))
    app.add_handler(CommandHandler("authors", author_command))
    app.add_handler(CommandHandler("books", show_all_books))
    app.add_handler(CommandHandler("recent", show_recent))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("book", book_command))
    app.add_handler(CommandHandler("author", author_command))
    app.add_handler(CommandHandler("addcontributor", add_contributor, filters=PRIVATE))
    app.add_handler(CommandHandler("removecontributor", remove_contributor, filters=PRIVATE))
    app.add_handler(CommandHandler("removebook", remove_book, filters=PRIVATE))

    app.add_handler(search_conv)
    app.add_handler(upload_conv)

    app.add_handler(CallbackQueryHandler(menu_callback, pattern="^main_menu$"))
    app.add_handler(CallbackQueryHandler(show_authors, pattern="^authors$"))
    app.add_handler(CallbackQueryHandler(author_callback, pattern=r"^author:\d+$"))
    app.add_handler(CallbackQueryHandler(show_all_books, pattern="^all_books$"))
    app.add_handler(CallbackQueryHandler(show_recent, pattern="^recent$"))
    app.add_handler(CallbackQueryHandler(show_book_callback, pattern=r"^book:\d+$"))
    app.add_handler(CallbackQueryHandler(download_callback, pattern=r"^download:\d+$"))
    app.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin$"))
    app.add_handler(CallbackQueryHandler(help_button, pattern="^help$"))

    print("================================")
    print("       BOOK LIBRARY BOT")
    print("================================")
    print("Database: OK")
    print("Roles: Owner / Contributor / User")
    print("Group mode: COMMANDS ONLY")
    print("Command menu: REGISTERED")
    print("Search: OK")
    print("Upload: PRIVATE CHAT")
    print("Download: OK")
    print("Bot is running...")
    print("================================")

    app.run_polling()

if __name__ == "__main__":
    main()
