from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu(role):
    rows = [
        [InlineKeyboardButton("🔎 Search Book", callback_data="search")],
        [InlineKeyboardButton("👤 Browse Authors", callback_data="authors")],
        [InlineKeyboardButton("📖 All Books", callback_data="all_books")],
        [InlineKeyboardButton("🕐 Recently Added", callback_data="recent")],
    ]
    if role in ("owner", "contributor"):
        rows.append([InlineKeyboardButton("➕ Add Book", callback_data="add_book")])
    if role == "owner":
        rows.append([InlineKeyboardButton("⚙️ Owner Panel", callback_data="admin")])
    rows.append([InlineKeyboardButton("ℹ️ Help", callback_data="help")])
    return InlineKeyboardMarkup(rows)

def home_button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
    ])

def book_buttons(books):
    rows = []
    for book in books:
        book_id, title = book[0], book[1]
        author = book[2] if len(book) > 2 else ""
        count = book[3] if len(book) > 3 else None
        label = f"📖 {title}"
        if author:
            label += f" — {author}"
        if isinstance(count, int):
            label += f" ({count})"
        rows.append([InlineKeyboardButton(label[:64], callback_data=f"book:{book_id}")])
    rows.append([InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")])
    return InlineKeyboardMarkup(rows)


def group_menu_markup(role):
    rows = [
        [InlineKeyboardButton("🔎 Search Book", callback_data="search")],
        [InlineKeyboardButton("👤 Browse Authors", callback_data="authors")],
        [InlineKeyboardButton("📖 All Books", callback_data="all_books")],
        [InlineKeyboardButton("🕐 Recently Added", callback_data="recent")],
    ]
    if role in ("owner", "contributor"):
        rows.append([InlineKeyboardButton("➕ Add Book", callback_data="add_book")])
    if role == "owner":
        rows.append([InlineKeyboardButton("⚙️ Owner Panel", callback_data="admin")])
    rows.append([InlineKeyboardButton("ℹ️ Help", callback_data="help")])
    return InlineKeyboardMarkup(rows)
