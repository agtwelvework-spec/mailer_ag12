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
        row.append(InlineKeyboardButton(text=f"📁 {genre_name}", callback_data=f"{context}_genre_{genre_id}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton(text="➕ Добавить жанр", callback_data="add_genre")])
    keyboard.append([InlineKeyboardButton(text="🔙 В главное меню", callback_data="main_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def genre_inside_files_menu(genre_type, genre_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️ Загрузить файлы", callback_data=f"upload_files_{genre_type}_{genre_id}")],
        [InlineKeyboardButton(text="📋 Список файлов", callback_data=f"list_files_{genre_type}_{genre_id}")],
        [InlineKeyboardButton(text="🚀 Начать рассылку", callback_data=f"start_mailing_{genre_type}_{genre_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu_{genre_type}s")]
    ])
def genre_inside_emails_menu(genre_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎤 Почты для Артистов (Биты)", callback_data=f"emails_edit_artist_{genre_id}")],
        [InlineKeyboardButton(text="🎹 Почты для Битмейкеров (Лупы)", callback_data=f"emails_edit_beatmaker_{genre_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="menu_emails")]
    ])

def emails_action_menu(genre_id, target_type):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️ Загрузить почты", callback_data=f"upload_emails_{target_type}_{genre_id}")],
        [InlineKeyboardButton(text="📋 Список почт", callback_data=f"list_emails_{target_type}_{genre_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data=f"emails_genre_{genre_id}")]
    ])
