import aiosqlite

DB_PATH = "bot_database.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # ... (таблица genres без изменений)
        
        # Таблица файлов (ДОБАВЛЕНО ПОЛЕ file_name)
        await db.execute("""CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            genre_id INTEGER,
            file_id TEXT UNIQUE,
            file_name TEXT, -- <-- НОВОЕ ПОЛЕ
            file_type TEXT, -- 'beat' или 'loop'
            sent INTEGER DEFAULT 0,
            FOREIGN KEY (genre_id) REFERENCES genres(id)
        )""")
        
        # ... (таблица emails без изменений)
        await db.commit()

# Обновляем функцию добавления файла
async def add_file(genre_id, file_id, file_name, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                "INSERT INTO files (genre_id, file_id, file_name, file_type) VALUES (?, ?, ?, ?)", 
                (genre_id, file_id, file_name, file_type)
            )
            await db.commit()
        except:
            pass

# Обновляем функцию получения списка (добавляем file_name)
async def get_files_by_genre(genre_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, file_id, file_name, sent FROM files WHERE genre_id=? AND file_type=?", 
            (genre_id, file_type)
        )
        return await cursor.fetchall()

# --- ФУНКЦИИ ДЛЯ ЖАНРОВ ---
async def add_genre(name):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO genres (name) VALUES (?)", (name,))
            await db.commit()
            return True
        except:
            return False

async def get_genres():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, name FROM genres")
        return await cursor.fetchall()

async def get_genre_name(genre_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT name FROM genres WHERE id=?", (genre_id,))
        result = await cursor.fetchone()
        return result[0] if result else "Неизвестный жанр"

# --- ФУНКЦИИ ДЛЯ ФАЙЛОВ ---
async def add_file(genre_id, file_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO files (genre_id, file_id, file_type) VALUES (?, ?, ?)", (genre_id, file_id, file_type))
            await db.commit()
        except:
            pass # Игнорируем дубликаты

async def get_files_by_genre(genre_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, file_id, sent FROM files WHERE genre_id=? AND file_type=?", (genre_id, file_type))
        return await cursor.fetchall()

async def get_unsent_files(genre_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, file_id FROM files WHERE genre_id=? AND file_type=? AND sent=0", (genre_id, file_type))
        return await cursor.fetchall()

async def mark_file_sent(file_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE files SET sent=1 WHERE id=?", (file_id,))
        await db.commit()

# --- ФУНКЦИИ ДЛЯ ПОЧТ ---
async def add_email(email, genre_id, target_type):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO emails (email, genre_id, target_type) VALUES (?, ?, ?)", (email, genre_id, target_type))
            await db.commit()
            return True
        except:
            return False

async def get_emails_by_genre(genre_id, target_type):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, email, sent FROM emails WHERE genre_id=? AND target_type=?", (genre_id, target_type))
        return await cursor.fetchall()
