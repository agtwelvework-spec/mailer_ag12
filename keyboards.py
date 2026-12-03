from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📧 Почты", callback_data="menu_emails"),
         InlineKeyboardButton(text="🎹 Биты", callback_data="menu_beats")],
        [InlineKeyboardButton(text="🎧 Лупы", callback_data="menu_loops")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu_settings")]
    ])

async def dynamic_genre_menu(genres, context):
    # context = 'beats', 'loops', 'emails'
    keyboard = []
    row = []
    for genre_id, genre_name in genres:
        # В callback передаем контекст и ID жанра (например: beats_genre_1)
        row.append(InlineKeyboardButton(text=f"📁 {genre_name}", callback_data=f"{context}_genre_{genre_id}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    # Кнопка "Добавить жанр"
    keyboard.append([InlineKeyboardButton(text="➕ Добавить жанр", callback_data="add_genre")])
    keyboard.append([InlineKeyboardButton(text="🔙 В главное меню", callback_data="main_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# Меню внутри жанра для Битов/Лупов
def genre_inside_files_menu(genre_type, genre_id):
    # genre_type = 'beat' или 'loop'
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️ Загрузить файлы", callback_data=f"upload_files_{genre_type}_{genre_id}")],
        [InlineKeyboardButton(text="📋 Список файлов", callback_data=f"list_files_{genre_type}_{genre_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu_{genre_type}s")]
    ])
