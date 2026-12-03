from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import add_file
from handlers.admin import AdminStates
from config import ADMIN_ID

router = Router()

@router.message(AdminStates.uploading_files, F.document | F.audio | F.voice)
async def handle_file_upload(message: Message, state: FSMContext):
    # Проверка на админа
    if message.from_user.id != ADMIN_ID:
        return

    # Достаем ID жанра из состояния
    data = await state.get_data()
    genre_id = data.get('upload_genre_id')
    file_type = data.get('upload_genre_type') # 'beat' или 'loop'
    
    if not genre_id:
        await message.answer("Ошибка: жанр не выбран. Зайдите в жанр заново.")
        return
        
    file_id = None
    if message.document: 
        file_id = message.document.file_id
    elif message.audio: 
        file_id = message.audio.file_id
    elif message.voice: 
        file_id = message.voice.file_id
    
    if file_id:
        await add_file(genre_id, file_id, file_type)
        await message.answer("✅ Файл добавлен в базу. Можете кидать следующий.")
