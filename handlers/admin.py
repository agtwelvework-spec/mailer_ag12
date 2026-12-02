from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import CommandStart # <-- ДОБАВЛЕН ИМПОРТ
from keyboards import main_menu, genre_menu, back_button
from database import add_genre, add_file, get_unsent_files, mark_file_sent

router = Router()

# Состояния для загрузки файлов
class UploadState(StatesGroup):
    waiting_for_genre = State()
    waiting_for_files = State()

# --- ДОБАВЛЕН ОБРАБОТЧИК /start ---
@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот для рассылок.\nВыберите действия по кнопкам ниже:", 
        reply_markup=main_menu()
    )
# -----------------------------------

@router.callback_query(F.data == "main_menu")
async def show_main_menu(call: CallbackQuery):
    await call.message.edit_text("Выберите действия по кнопкам ниже:", reply_markup=main_menu())

@router.callback_query(F.data == "menu_beats")
async def show_beats_menu(call: CallbackQuery):
    await call.message.edit_text("🎹 Управление Битами (для Артистов):", reply_markup=genre_menu("beat"))

@router.callback_query(F.data == "menu_loops")
async def show_loops_menu(call: CallbackQuery):
    await call.message.edit_text("🎧 Управление Лупами (для Битмейкеров):", reply_markup=genre_menu("loop"))

@router.callback_query(F.data.startswith("add_genre_"))
async def ask_genre_name(call: CallbackQuery, state: FSMContext):
    genre_type = call.data.split("_")[2]
    await state.update_data(genre_type=genre_type)
    await call.message.answer("Введите название жанра (например: Trap, Drill):")
    await state.set_state(UploadState.waiting_for_genre)

@router.message(UploadState.waiting_for_genre)
async def save_genre(message: Message, state: FSMContext):
    data = await state.get_data()
    genre_type = data['genre_type']
    genre_name = message.text
    
    success = await add_genre(genre_name, genre_type)
    if success:
        await message.answer(f"✅ Жанр '{genre_name}' добавлен для {genre_type}!")
    else:
        await message.answer("❌ Такой жанр уже есть.")
    
    await state.clear()
    # Возвращаем в меню
    await message.answer("Главное меню:", reply_markup=main_menu())
