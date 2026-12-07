import aiosqlite
from config import DB_PATH

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    telegram_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    username TEXT,
    role TEXT NOT NULL DEFAULT 'user'
        CHECK(role IN ('owner','contributor','user')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS authors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE
);

CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id INTEGER NOT NULL,
    title TEXT NOT NULL COLLATE NOCASE,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(author_id) REFERENCES authors(id) ON DELETE CASCADE,
    UNIQUE(author_id, title)
);

CREATE TABLE IF NOT EXISTS editions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    language TEXT NOT NULL COLLATE NOCASE,
    version TEXT NOT NULL DEFAULT 'Original' COLLATE NOCASE,
    volume TEXT NOT NULL DEFAULT '1' COLLATE NOCASE,
    file_id TEXT NOT NULL,
    file_name TEXT,
    uploaded_by INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(book_id) REFERENCES books(id) ON DELETE CASCADE,
    FOREIGN KEY(uploaded_by) REFERENCES users(telegram_id) ON DELETE SET NULL,
    UNIQUE(book_id, language, version, volume)
);
"""

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(SCHEMA)
        await db.commit()

async def upsert_user(telegram_id, name, username, role=None):
    async with aiosqlite.connect(DB_PATH) as db:
        if role is None:
            await db.execute("""
                INSERT INTO users(telegram_id,name,username)
                VALUES(?,?,?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    name=excluded.name,
                    username=excluded.username
            """, (telegram_id, name, username))
        else:
            await db.execute("""
                INSERT INTO users(telegram_id,name,username,role)
                VALUES(?,?,?,?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    name=excluded.name,
                    username=excluded.username,
                    role=excluded.role
            """, (telegram_id, name, username, role))
        await db.commit()

async def get_role(telegram_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT role FROM users WHERE telegram_id=?", (telegram_id,))
        row = await cur.fetchone()
        return row[0] if row else "user"

async def set_role(telegram_id, role):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "UPDATE users SET role=? WHERE telegram_id=?",
            (role, telegram_id)
        )
        await db.commit()
        return cur.rowcount > 0

async def get_user(telegram_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT telegram_id,name,username,role FROM users WHERE telegram_id=?",
            (telegram_id,)
        )
        return await cur.fetchone()

async def get_or_create_author(db, name):
    name = name.strip()
    await db.execute("INSERT OR IGNORE INTO authors(name) VALUES(?)", (name,))
    cur = await db.execute(
        "SELECT id,name FROM authors WHERE name=? COLLATE NOCASE", (name,)
    )
    return await cur.fetchone()

async def find_or_create_book(title, author_name, description=None):
    async with aiosqlite.connect(DB_PATH) as db:
        author_id, _ = await get_or_create_author(db, author_name)
        cur = await db.execute("""
            SELECT id,title FROM books
            WHERE author_id=? AND title=? COLLATE NOCASE
        """, (author_id, title.strip()))
        book = await cur.fetchone()

        if book:
            if description:
                await db.execute(
                    "UPDATE books SET description=? WHERE id=? AND (description IS NULL OR description='')",
                    (description, book[0])
                )
            await db.commit()
            return book[0], book[1], False

        cur = await db.execute(
            "INSERT INTO books(author_id,title,description) VALUES(?,?,?)",
            (author_id, title.strip(), description)
        )
        book_id = cur.lastrowid
        await db.commit()
        return book_id, title.strip(), True

async def add_or_replace_edition(book_id, language, version, volume, file_id, file_name, uploaded_by):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO editions
            (book_id,language,version,volume,file_id,file_name,uploaded_by)
            VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(book_id,language,version,volume)
            DO UPDATE SET
                file_id=excluded.file_id,
                file_name=excluded.file_name,
                uploaded_by=excluded.uploaded_by,
                created_at=CURRENT_TIMESTAMP
        """, (book_id, language.strip(), version.strip(), volume.strip(),
              file_id, file_name, uploaded_by))
        await db.commit()

async def get_book(book_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT b.id,b.title,a.name,b.description,b.created_at
            FROM books b JOIN authors a ON a.id=b.author_id
            WHERE b.id=?
        """, (book_id,))
        return await cur.fetchone()

async def get_book_editions(book_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT id,language,version,volume,file_id,file_name,created_at
            FROM editions
            WHERE book_id=?
            ORDER BY language COLLATE NOCASE, version COLLATE NOCASE, volume COLLATE NOCASE
        """, (book_id,))
        return await cur.fetchall()

async def get_edition(edition_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT id,book_id,language,version,volume,file_id,file_name
            FROM editions WHERE id=?
        """, (edition_id,))
        return await cur.fetchone()

async def search_books(query):
    q = query.strip()
    if not q:
        return []
    p = f"%{q}%"
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT b.id,b.title,a.name,COUNT(e.id) AS editions
            FROM books b
            JOIN authors a ON a.id=b.author_id
            LEFT JOIN editions e ON e.book_id=b.id
            WHERE b.title LIKE ? OR a.name LIKE ?
            GROUP BY b.id
            ORDER BY b.title COLLATE NOCASE
            LIMIT 30
        """, (p,p))
        return await cur.fetchall()

async def list_authors():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT a.id,a.name,COUNT(b.id)
            FROM authors a LEFT JOIN books b ON b.author_id=a.id
            GROUP BY a.id
            HAVING COUNT(b.id) > 0
            ORDER BY a.name COLLATE NOCASE
        """)
        return await cur.fetchall()

async def books_by_author(author_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT b.id,b.title,b.created_at,COUNT(e.id)
            FROM books b
            LEFT JOIN editions e ON e.book_id=b.id
            WHERE b.author_id=?
            GROUP BY b.id
            ORDER BY datetime(b.created_at) DESC
        """, (author_id,))
        return await cur.fetchall()

async def all_books(limit=30, offset=0):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("""
            SELECT b.id,b.title,a.name,b.created_at,COUNT(e.id)
            FROM books b
            JOIN authors a ON a.id=b.author_id
            LEFT JOIN editions e ON e.book_id=b.id
            GROUP BY b.id
            ORDER BY datetime(b.created_at) DESC
            LIMIT ? OFFSET ?
        """, (limit,offset))
        return await cur.fetchall()

async def recent_books(limit=15):
    return await all_books(limit, 0)

async def delete_book(book_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("DELETE FROM books WHERE id=?", (book_id,))
        await db.commit()
        return cur.rowcount > 0

async def delete_edition(edition_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("DELETE FROM editions WHERE id=?", (edition_id,))
        await db.commit()
        return cur.rowcount > 0
