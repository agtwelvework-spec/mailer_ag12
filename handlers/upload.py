from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import add_file
from handlers.admin import AdminStates
from config import ADMIN_ID

router = Router()

@router.message(AdminStates.uploading_files, F.document | F.audio | F.voice)
async def handle_file_upload(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    data = await state.get_data()
    genre_id = data.get('upload_genre_id')
    file_type = data.get('upload_genre_type')
    
    if not genre_id:
        await message.answer("Ошибка: жанр не выбран. Зайдите в жанр заново.")
        return
        
    file_id = None
    file_name = "Без названия" # Значение по умолчанию

    # Пытаемся вытащить имя файла
    if message.document: 
        file_id = message.document.file_id
        file_name = message.document.file_name
    elif message.audio: 
        file_id = message.audio.file_id
        file_name = message.audio.file_name or message.audio.title or "Аудио"
    elif message.voice: 
        file_id = message.voice.file_id
        file_name = "Голосовое сообщение"
    
    if file_id:
        await add_file(genre_id, file_id, file_name, file_type)
        await message.answer(f"✅ Файл <b>{file_name}</b> добавлен в базу. Можете кидать следующий.")
