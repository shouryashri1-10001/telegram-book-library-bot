# 📚 Telegram Book Library Bot

A Telegram book-library bot built with `python-telegram-bot` and `aiosqlite`, featuring role-based permissions (`Owner`, `Contributor`, `User`), multi-edition support (language, version, volume), private-chat uploads, and command-only group mode.

## Features

- **Search & Browse:** Search books by title or author, browse all books, view recently added titles, or filter by author.
- **Multi-Edition Support:** Store multiple languages, versions, and volumes under a single book record.
- **Telegram `file_id` Storage:** Book files remain hosted on Telegram using `file_id`; the server stores only metadata in SQLite (`database/library.db`).
- **Role-Based Access Control:**
  - **Owner** (`OWNER_ID`): Full access, including managing contributors and deleting books.
  - **Contributor:** Can upload and update book editions in private chat.
  - **User:** Can search, browse, and download stored editions.
- **Group Mode:** Designed to ignore ordinary group chatter when **Group Privacy** is enabled in `@BotFather` (see [`GROUP_MODE.md`](GROUP_MODE.md)).
- **Auto-Registered Commands:** Registers separate command menus for private chats and groups at startup.
- **Docker Ready:** Includes a `Dockerfile` and `.dockerignore` for containerized deployment.

## Commands

### General Commands
| Command | Description | Scope |
| --- | --- | --- |
| `/start` | Open the main library menu | Private chat |
| `/library` | Open the group library menu | Groups |
| `/search <query>` | Search books by title or author | Private & Groups |
| `/authors` | Browse all authors | Private & Groups |
| `/author <author_id>` | Show books by a specific author ID | Private & Groups |
| `/books` | Browse all books | Private & Groups |
| `/recent` | Show recently added books | Private & Groups |
| `/book <book_id>` | Open a book and its downloadable editions | Private & Groups |
| `/myid` | Show your numeric Telegram user ID | Private & Groups |
| `/help` | Show help information | Private & Groups |
| `/cancel` | Cancel an active search or upload prompt | Private chat |

### Owner Commands (Private Chat)
| Command | Description |
| --- | --- |
| `/addcontributor <telegram_id>` | Grant a user contributor upload permissions |
| `/removecontributor <telegram_id>` | Revert a contributor back to standard user |
| `/removebook <book_id>` | Remove a book and its editions from the database |

## Quick Start

### Option 1: Run with Python

1. **Install Python 3.10+** and dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your credentials:
   ```env
   BOT_TOKEN=your_botfather_token
   OWNER_ID=your_numeric_telegram_id
   ```
3. **Start the bot:**
   ```bash
   python bot.py
   ```

### Option 2: Run with Docker

```bash
docker build -t telegram-book-library-bot .
docker run -d --name book-library-bot --env-file .env telegram-book-library-bot
```

## Group Mode Setup

See [`GROUP_MODE.md`](GROUP_MODE.md) for instructions on enabling **Group Privacy** in `@BotFather` so the bot only responds to commands and interactions in groups.

## Project Structure

```text
.
├── bot.py                 # Entrypoint, command registration, and handler wiring
├── config.py              # Environment loading and database/log paths
├── database.py            # Async SQLite schema and queries
├── handlers/
│   ├── admin.py           # Owner panel and contributor/book management
│   ├── authors.py         # Author browsing handlers
│   ├── books.py           # All books, recent books, and /book command
│   ├── search.py          # Book search and document download handlers
│   ├── start.py           # /start and /myid commands
│   └── upload.py          # Private-chat multi-step book upload workflow
├── utils/
│   ├── helpers.py         # Inline keyboard markups
│   └── permissions.py     # Role registration and permission checks
├── database/              # Local SQLite database directory (gitignored)
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Security Notice

Never commit `.env` or share your BotFather token. `.gitignore` is configured to exclude `.env`, `database/library.db`, and `logs/*.log`.
