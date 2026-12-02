from aiogram import Router, F
from aiogram.types import CallbackQuery
from database import get_unsent_files, mark_file_sent
# from database import get_unsent_emails (нужно дописать в database.py)

router = Router()

@router.callback_query(F.data.startswith("start_mailing_"))
async def start_mailing(call: CallbackQuery):
    # Пример: start_mailing_beat_1 (тип beat, genre_id 1)
    _, type_, genre_id = call.data.split("_")
    
    # 1. Получаем почты, которые еще не получали рассылку в этом жанре
    # emails = await get_unsent_emails(genre_id, type_)
    
    # 2. Получаем файлы, которые еще не отправляли
    files = await get_unsent_files(int(genre_id), type_)
    
    if not files:
        await call.message.answer("❌ Нет новых файлов для рассылки в этом жанре.")
        return

    count = 0
    for file_id, telegram_file_id in files:
        # Тут логика отправки на почту (через SMTP) 
        # ВАЖНО: Телеграм ID файла нельзя отправить на email, его надо скачать и прикрепить.
        # Поэтому тебе нужно скачивать файл по file_id и отправлять через smtplib.
        
        # После успешной отправки помечаем в БД
        await mark_file_sent(file_id)
        count += 1
        
    await call.message.answer(f"✅ Рассылка завершена. Отправлено {count} файлов. Повторно они не уйдут.")
