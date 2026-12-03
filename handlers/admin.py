import re
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import CommandStart
from keyboards import (main_menu, dynamic_genre_menu, genre_inside_files_menu,
                       genre_inside_emails_menu, emails_action_menu)
from database import (add_genre, get_genres, get_genre_name, get_files_by_genre,
                      add_email, get_emails_by_genre)

router = Router()

class AdminStates(StatesGroup):
    waiting_for_genre = State()
    uploading_files = State()
    uploading_emails = State()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Выбери действие:", reply_markup=main_menu())

@router.callback_query(F.data == "main_menu")
async def show_main_menu(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text("Выберите действия по кнопкам ниже:", reply_markup=main_menu())

# --- БИТЫ И ЛУПЫ ---
@router.callback_query(F.data == "menu_beats")
async def show_beats_menu(call: CallbackQuery):
    genres = await get_genres()
    await call.message.edit_text("🎹 Выберите жанр битов:", reply_markup=await dynamic_genre_menu(genres, "beats"))

@router.callback_query(F.data == "menu_loops")
async def show_loops_menu(call: CallbackQuery):
    genres = await get_genres()
    await call.message.edit_text("🎧 Выберите жанр лупов:", reply_markup=await dynamic_genre_menu(genres, "loops"))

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
    await message.answer("Главное меню:", reply_markup=main_menu())

@router.callback_query(F.data.startswith("beats_genre_") | F.data.startswith("loops_genre_"))
async def show_genre_files(call: CallbackQuery):
    parts = call.data.split("_")
    context = parts[0]
    genre_id = int(parts[2])
    genre_type = 'beat' if context == 'beats' else 'loop'
    genre_name = await get_genre_name(genre_id)
    await call.message.edit_text(
        f"📁 Жанр: <b>{genre_name}</b>\nЧто будем делать?",
        reply_markup=genre_inside_files_menu(genre_type, genre_id)
    )

@router.callback_query(F.data.startswith("upload_files_"))
async def upload_files_prompt(call: CallbackQuery, state: FSMContext):
    _, _, genre_type, genre_id = call.data.split("_")
    await state.update_data(upload_genre_id=int(genre_id), upload_genre_type=genre_type)
    await state.set_state(AdminStates.uploading_files)
    await call.message.answer("Режим загрузки включен. Отправляйте файлы (документы/аудио).\nЧтобы выйти, нажмите /start.")

@router.callback_query(F.data.startswith("list_files_"))
async def list_files(call: CallbackQuery):
    _, _, genre_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    files = await get_files_by_genre(genre_id, genre_type)
    if not files:
        await call.message.answer("📂 В этом жанре пока нет файлов.")
        return
    text = f"📋 Список файлов ({len(files)} шт.):\n\n"
    for index, (db_id, tg_file_id, file_name, sent) in enumerate(files, start=1):
        status = "✅ Отправлен" if sent else "⏳ Не отправлен"
        display_name = file_name
        if len(display_name) > 30:
            display_name = display_name[:27] + "..."
        text += f"{index}. <b>{display_name}</b> — {status}\n"
    await call.message.answer(text)

# --- ПОЧТЫ ---
@router.callback_query(F.data == "menu_emails")
async def show_emails_menu(call: CallbackQuery):
    genres = await get_genres()
    await call.message.edit_text("📧 Выберите жанр для почт:", reply_markup=await dynamic_genre_menu(genres, "emails"))

@router.callback_query(F.data.startswith("emails_genre_"))
async def show_genre_emails(call: CallbackQuery):
    genre_id = int(call.data.split("_")[2])
    genre_name = await get_genre_name(genre_id)
    await call.message.edit_text(
        f"📧 Жанр: <b>{genre_name}</b>\nКому будем загружать почты?",
        reply_markup=genre_inside_emails_menu(genre_id)
    )

@router.callback_query(F.data.startswith("emails_edit_"))
async def show_emails_actions(call: CallbackQuery):
    _, _, target_type, genre_id = call.data.split("_")
    target_text = "Артистов" if target_type == "artist" else "Битмейкеров"
    await call.message.edit_text(
        f"Управление почтами {target_text}:",
        reply_markup=emails_action_menu(int(genre_id), target_type)
    )

@router.callback_query(F.data.startswith("upload_emails_"))
async def upload_emails_prompt(call: CallbackQuery, state: FSMContext):
    _, _, target_type, genre_id = call.data.split("_")
    await state.update_data(email_genre_id=int(genre_id), email_target_type=target_type)
    await state.set_state(AdminStates.uploading_emails)
    await call.message.answer("Отправьте список email-ов (каждый с новой строки).\n\nПример:\nmail1@gmail.com\nmail2@mail.ru")

@router.message(AdminStates.uploading_emails)
async def process_emails(message: Message, state: FSMContext):
    data = await state.get_data()
    genre_id = data['email_genre_id']
    target_type = data['email_target_type']
    emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', message.text)
    if not emails:
        await message.answer("❌ Не найдено ни одного email-а. Попробуйте еще раз.")
        return
    added_count = 0
    duplicate_count = 0
    for email in emails:
        success = await add_email(email, genre_id, target_type)
        if success:
            added_count += 1
        else:
            duplicate_count += 1
    await message.answer(f"✅ Обработано! Добавлено новых: {added_count}\n♻️ Дубликатов (уже были): {duplicate_count}")
    await state.clear()
    await message.answer("Готово. Выберите действие:", reply_markup=main_menu())

@router.callback_query(F.data.startswith("list_emails_"))
async def list_emails(call: CallbackQuery):
    _, _, target_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    emails = await get_emails_by_genre(genre_id, target_type)
    if not emails:
        await call.message.answer("📂 В этом списке пока нет почт.")
        return
    text = f"📧 Список почт ({len(emails)} шт.):\n\n"
    for index, (db_id, email, sent) in enumerate(emails, start=1):
        status = "✅ Отправлен" if sent else "⏳ Не отправлен"
        text += f"{index}. {email} — {status}\n"
        if index >= 30:
            text += "\n... и другие (показаны не все)."
            break
    await call.message.answer(text)
            
        text += f"{index}. <b>{display_name}</b> — {status}\n"

    await call.message.answer(text)
