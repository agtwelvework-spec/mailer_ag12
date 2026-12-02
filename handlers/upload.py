from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import add_file
from handlers.admin import UploadState
from config import ADMIN_ID
from config import BOT_TOKEN

router = Router()

@router.message(F.document | F.audio | F.voice, F.from_user.id == ADMIN_ID) # Только для админа
async def handle_batch_upload(message: Message, state: FSMContext):
    # В реальности тут надо выбрать жанр. Для примера берем ID жанра из состояния
    data = await state.get_data()
    genre_id = data.get('genre_id', 1) # Допустим, 1 - Trap
    file_type = data.get('file_type', 'beat')
    
    file_id = None
    if message.document: file_id = message.document.file_id
    elif message.audio: file_id = message.audio.file_id
    elif message.voice: file_id = message.voice.file_id
    
    if file_id:
        await add_file(genre_id, file_id, file_type)
        await message.answer("✅ Файл добавлен в базу. Можете кидать следующий.")
    else:
        await message.answer("❌ Не удалось распознать файл.")
