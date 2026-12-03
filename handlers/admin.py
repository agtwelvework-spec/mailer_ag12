from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import CommandStart
from keyboards import main_menu, dynamic_genre_menu, genre_inside_files_menu
from database import add_genre, get_genres, get_genre_name, get_files_by_genre

router = Router()

# Состояния
class AdminStates(StatesGroup):
    waiting_for_genre = State()
    uploading_files = State() # Состояние для загрузки файлов

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Выбери действие:", reply_markup=main_menu())

@router.callback_query(F.data == "main_menu")
async def show_main_menu(call: CallbackQuery, state: FSMContext):
    await state.clear() # Сбрасываем состояния при выходе в меню
    await call.message.edit_text("Выберите действия по кнопкам ниже:", reply_markup=main_menu())

# --- МЕНЮ БИТОВ И ЛУПОВ ---
@router.callback_query(F.data == "menu_beats")
async def show_beats_menu(call: CallbackQuery):
    genres = await get_genres()
    await call.message.edit_text("🎹 Выберите жанр битов:", reply_markup=await dynamic_genre_menu(genres, "beats"))

@router.callback_query(F.data == "menu_loops")
async def show_loops_menu(call: CallbackQuery):
    genres = await get_genres()
    await call.message.edit_text("🎧 Выберите жанр лупов:", reply_markup=await dynamic_genre_menu(genres, "loops"))

# --- ДОБАВЛЕНИЕ ЖАНРА ---
@router.callback_query(F.data == "add_genre")
async def ask_genre_name(call: CallbackQuery, state: FSMContext):
    await call.message.answer("Введите название жанра (например: Trap, Afro):")
    await state.set_state(AdminStates.waiting_for_genre)

@router.message(AdminStates.waiting_for_genre)
async def save_genre(message: Message, state: FSMContext):
    genre_name = message.text
    success = await add_genre(genre_name)
    if success:
        await message.answer(f"✅ Жанр '{genre_name}' добавлен!")
    else:
        await message.answer("❌ Такой жанр уже есть.")
    
    await state.clear()
    # Возвращаем в меню
    await message.answer("Главное меню:", reply_markup=main_menu())

# --- ВХОД В ЖАНР (ДЛЯ БИТОВ И ЛУПОВ) ---
@router.callback_query(F.data.startswith("beats_genre_") | F.data.startswith("loops_genre_"))
async def show_genre_files(call: CallbackQuery):
    parts = call.data.split("_")
    context = parts[0] # beats или loops
    genre_id = int(parts[2])
    genre_type = 'beat' if context == 'beats' else 'loop'
    
    genre_name = await get_genre_name(genre_id)
    await call.message.edit_text(
        f"📁 Жанр: <b>{genre_name}</b>\nЧто будем делать?", 
        reply_markup=genre_inside_files_menu(genre_type, genre_id)
    )

# --- КНОПКА "ЗАГРУЗИТЬ ФАЙЛЫ" ---
@router.callback_query(F.data.startswith("upload_files_"))
async def upload_files_prompt(call: CallbackQuery, state: FSMContext):
    # upload_files_beat_1
    _, _, genre_type, genre_id = call.data.split("_")
    
    # Сохраняем в состояние, куда грузить файлы
    await state.update_data(upload_genre_id=int(genre_id), upload_genre_type=genre_type)
    await state.set_state(AdminStates.uploading_files)
    
    await call.message.answer("Режим загрузки включен. Отправляйте файлы (документы/аудио).\nЧтобы выйти, нажмите /start или выберите другое меню.")

from database import get_files_by_genre # Добавь этот импорт в начало файла (или допиши к существующему)

# --- СПИСОК ФАЙЛОВ ---
@router.callback_query(F.data.startswith("list_files_"))
async def list_files(call: CallbackQuery):
    # callback_data = list_files_beat_1
    _, _, genre_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    
    # Получаем все файлы для этого жанра
    files = await get_files_by_genre(genre_id, genre_type)
    
    if not files:
        await call.message.answer("📂 В этом жанре пока нет файлов.")
        return

    # Формируем текст. Так как файлов может быть много, 
    # лучше выводить их списком (можно добавить пагинацию позже).
    text = f"📋 Список файлов ({len(files)} шт.):\n\n"
    
    for index, (file_id, tg_file_id, sent) in enumerate(files, start=1):
        # Проверяем, отправлялся ли файл
        status = "✅ Отправлен" if sent else "⏳ Не отправлен"
        
        # Для красоты можно вывести тип файла, но у нас его нет в кортеже из этой функции,
        # так как мы фильтруем по типу. Просто выводим ID и статус.
        text += f"{index}. ID: <code>{tg_file_id[:10]}...</code> — {status}\n"
        
        # Если файлов очень много, Telegram не пропустит длинное сообщение (лимит 4096 символов).
        # Ограничим вывод первыми 20 файлами для примера.
        if index >= 20:
            text += "\n... и другие (показаны не все)."
            break

    await call.message.answer(text)
