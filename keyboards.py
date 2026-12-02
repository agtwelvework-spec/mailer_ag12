from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📧 Почты", callback_data="menu_emails"),
         InlineKeyboardButton(text="🎹 Биты", callback_data="menu_beats")],
        [InlineKeyboardButton(text="🎧 Лупы", callback_data="menu_loops")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu_settings")]
    ])
    return kb

def back_button():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ])

def genre_menu(genre_type):
    # Кнопка "Добавить жанр" + список существующих
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить жанр", callback_data=f"add_genre_{genre_type}")],
        # Здесь можно динамически выводить список жанров из БД
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ])
    return kb
