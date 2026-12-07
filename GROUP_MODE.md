# Group Mode — Version 1.2

The bot is designed to **ignore normal group messages**.

## 1. BotFather privacy

Open `@BotFather`:

1. `/mybots`
2. Select the Book Library Bot
3. `Bot Settings`
4. `Group Privacy`
5. Choose **Enable**

With privacy enabled, Telegram sends the bot commands, relevant interactions, and replies/mentions instead of every ordinary group message.

## 2. Group commands

- `/library` — open the group library menu
- `/search BOOK NAME` — search by title or author
- `/authors` — browse authors
- `/books` — all books
- `/recent` — recently added
- `/book BOOK_ID` — open a book and its editions/files
- `/help` — help

## 3. Uploads

Book uploads are intentionally handled in the bot's **private chat**. This prevents an upload conversation from accidentally consuming ordinary group messages.

Owner/contributor flow:

1. Open the bot privately.
2. Press **Add Book**.
3. Enter title, author, description, language, version, volume.
4. Send the book as a Telegram Document.
5. The bot stores the Telegram `file_id` in SQLite.

The actual book file remains in Telegram; the server stores only metadata and the `file_id`.
