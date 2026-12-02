import aiosqlite

DB_PATH = "bot_database.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Таблица жанров (например: Trap, Drill, Lo-Fi)
        await db.execute("""CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            type TEXT -- 'beat' или 'loop'
        )""")
        
        # Таблица файлов (биты и лупы)
        await db.execute("""CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            genre_id INTEGER,
            file_id TEXT UNIQUE, -- ID файла в телеграм
            file_type TEXT, -- 'beat' или 'loop'
            sent INTEGER DEFAULT 0, -- 0 = не отправлен, 1 = отправлен
            FOREIGN KEY (genre_id) REFERENCES genres(id)
        )""")
        
        # Таблица почт
        await db.execute("""CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            type TEXT, -- 'artist' (для битов) или 'beatmaker' (для лупов)
            genre_id INTEGER,
            sent INTEGER DEFAULT 0, -- 0 = не отправлен, 1 = отправлен
            FOREIGN KEY (genre_id) REFERENCES genres(id)
        )""")
        await db.commit()

# Функция добавления жанра
async def add_genre(name, type_):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO genres (name, type) VALUES (?, ?)", (name, type_))
            await db.commit()
            return True
        except:
            return False

# Функция добавления файла
async def add_file(genre_id, file_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO files (genre_id, file_id, file_type) VALUES (?, ?, ?)", (genre_id, file_id, file_type))
            await db.commit()
        except:
            pass # Игнорируем дубликаты

# Получить файлы по жанру, которые еще не отправлены
async def get_unsent_files(genre_id, file_type):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, file_id FROM files WHERE genre_id=? AND file_type=? AND sent=0", (genre_id, file_type))
        return await cursor.fetchall()

# Пометить файл как отправленный
async def mark_file_sent(file_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE files SET sent=1 WHERE id=?", (file_id,))
        await db.commit()

# Аналогичные функции для почт (добавь по аналогии)
