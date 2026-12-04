import os
import base64
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
from database import get_unsent_files, get_emails_by_genre, mark_file_sent, mark_email_sent, get_genre_name
from config import TOKEN_FILE

router = Router()

def get_gmail_service():
    creds = Credentials.from_authorized_user_file(TOKEN_FILE, ["https://www.googleapis.com/auth/gmail.send"])
    return build("gmail", "v1", credentials=creds)

@router.callback_query(F.data.startswith("start_mailing_"))
async def start_mailing(call: CallbackQuery, bot: Bot):
    _, _, file_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    
    target_type = "artist" if file_type == "beat" else "beatmaker"
    genre_name = await get_genre_name(genre_id)
    
    await call.message.edit_text(f"⏳ Начинаю рассылку через Gmail API для жанра <b>{genre_name}</b>...")

    files = await get_unsent_files(genre_id, file_type)
    emails = await get_emails_by_genre(genre_id, target_type)

    if not files:
        await call.message.answer("❌ Нет неотправленных файлов.")
        return
    if not emails:
        await call.message.answer("❌ Нет неотправленных почт.")
        return

    service = get_gmail_service()
    success_count = 0

    for file_id, tg_file_id, file_name in files:
        temp_path = f"temp_{tg_file_id}.mp3"
        await bot.download(tg_file_id, destination=temp_path)

        with open(temp_path, "rb") as f:
            file_data = f.read()

        for email_id, email_address, sent in emails:
            if sent: continue

            try:
                msg = EmailMessage()
                msg["To"] = email_address
                msg["Subject"] = f"New {file_type} pack by agtwelve"
                msg.set_content(f"""Hey it's agtwelve from instagram

I’m listening to ur stuff, you do something that actually made me replay it. I won’t flood u with a link to my whole catalog, here’s just a beatpack i made that has a similar ur vibe

Lemme know what you think im genuinely curious. And if it’s not ur thing, no worries at all, don’t sweat it""")
                msg.add_attachment(file_data, maintype="audio", subtype="mpeg", filename=file_name)

                raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
                service.users().messages().send(userId="me", body={"raw": raw}).execute()

                await mark_file_sent(file_id)
                await mark_email_sent(email_id)
                success_count += 1
            except Exception as e:
                print(f"Ошибка для {email_address}: {e}")

        if os.path.exists(temp_path):
            os.remove(temp_path)

    await call.message.answer(f"✅ Рассылка завершена! Отправлено: {success_count}")
