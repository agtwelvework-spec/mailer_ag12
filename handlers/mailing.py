import os
import base64
import resend
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
from database import get_unsent_files, get_emails_by_genre, mark_file_sent, mark_email_sent, get_genre_name
from config import RESEND_API_KEY

router = Router()
resend.api_key = RESEND_API_KEY

@router.callback_query(F.data.startswith("start_mailing_"))
async def start_mailing(call: CallbackQuery, bot: Bot):
    _, _, file_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    
    target_type = "artist" if file_type == "beat" else "beatmaker"
    genre_name = await get_genre_name(genre_id)
    
    await call.message.edit_text(f"⏳ Начинаю рассылку для жанра <b>{genre_name}</b>...")

    files = await get_unsent_files(genre_id, file_type)
    emails = await get_emails_by_genre(genre_id, target_type)

    if not files:
        await call.message.answer("❌ Нет неотправленных файлов в этом жанре.")
        return
    if not emails:
        await call.message.answer("❌ Нет неотправленных почт в этом жанре.")
        return

    await call.message.answer(f"📦 Файлов к отправке: {len(files)}\n📧 Почтам к отправке: {len(emails)}")

    success_count = 0
    for file_id, tg_file_id, file_name in files:
        temp_path = f"temp_{tg_file_id}.mp3"
        await bot.download(tg_file_id, destination=temp_path)

        # Читаем файл и кодируем в Base64 для Resend
        with open(temp_path, "rb") as f:
            file_content = base64.b64encode(f.read()).decode("utf-8")

        for email_id, email_address, sent in emails:
            if sent:
                continue

            try:
                params = {
                    "from": "onboarding@resend.dev", # Замени на свой домен, когда подтвердишь его в Resend
                    "to": [email_address],
                    "subject": f"Новый {file_type} в жанре {genre_name}",
                    "html": f"<p>Привет! Вот свежий материал в жанре {genre_name}.</p>",
                    "attachments": [
                        {
                            "filename": file_name,
                            "content": file_content,
                        }
                    ],
                }
                # Отправляем
                resend.Emails.send(params)
                
                await mark_file_sent(file_id)
                await mark_email_sent(email_id)
                success_count += 1
                
            except Exception as e:
                print(f"Ошибка отправки на {email_address}: {e}")

        if os.path.exists(temp_path):
            os.remove(temp_path)

    await call.message.answer(f"✅ Рассылка завершена!\nУспешно отправлено писем: {success_count}")
