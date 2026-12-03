import os
import aiosmtplib
from email.message import EmailMessage
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from database import get_unsent_files, get_emails_by_genre, mark_file_sent, mark_email_sent, get_genre_name
from config import SMTP_EMAIL, SMTP_PASSWORD, SMTP_SERVER, SMTP_PORT

router = Router()

@router.callback_query(F.data.startswith("start_mailing_"))
async def start_mailing(call: CallbackQuery, bot: Bot):
    # callback_data = start_mailing_beat_1 (тип, genre_id)
    _, _, file_type, genre_id = call.data.split("_")
    genre_id = int(genre_id)
    
    # Определяем, кому шлем (артистам или битмейкерам)
    target_type = "artist" if file_type == "beat" else "beatmaker"
    
    genre_name = await get_genre_name(genre_id)
    
    await call.message.edit_text(f"⏳ Начинаю рассылку для жанра <b>{genre_name}</b>...")

    # 1. Получаем данные из БД
    files = await get_unsent_files(genre_id, file_type)
    emails = await get_emails_by_genre(genre_id, target_type)

    if not files:
        await call.message.answer("❌ Нет неотправленных файлов в этом жанре.")
        return
    if not emails:
        await call.message.answer("❌ Нет неотправленных почт в этом жанре.")
        return

    await call.message.answer(f"📦 Файлов к отправке: {len(files)}\n📧 Почтам к отправке: {len(emails)}")

    # 2. Настраиваем SMTP
    try:
        smtp_client = aiosmtplib.SMTP(
            hostname=SMTP_SERVER, 
            port=SMTP_PORT, 
            use_tls=True
        )
        await smtp_client.connect()
        await smtp_client.login(SMTP_EMAIL, SMTP_PASSWORD)
    except Exception as e:
        await call.message.answer(f"❌ Ошибка подключения к почте: {e}")
        return

    # 3. Цикл отправки
    success_count = 0
    for file_id, tg_file_id, file_name in files:
        # Скачиваем файл из Telegram во временную папку
        temp_path = f"temp_{tg_file_id}.mp3"
        await bot.download(tg_file_id, destination=temp_path)

        for email_id, email_address, sent in emails:
            if sent: 
                continue # Пропускаем, если уже отправляли

            try:
                # Формируем письмо
                msg = EmailMessage()
                msg["From"] = SMTP_EMAIL
                msg["To"] = email_address
                msg["Subject"] = f"Новый {file_type} в жанре {genre_name}"
                msg.set_content(f"Привет! Вот свежий материал в жанре {genre_name}.")

                # Прикрепляем файл
                with open(temp_path, "rb") as f:
                    msg.add_attachment(f.read(), maintype="audio", subtype="mpeg", filename=file_name)

                # Отправляем
                await smtp_client.send_message(msg)
                
                # Помечаем в БД как отправленное
                await mark_file_sent(file_id)
                await mark_email_sent(email_id)
                success_count += 1
                
            except Exception as e:
                print(f"Ошибка отправки на {email_address}: {e}")

        # Удаляем временный файл
        if os.path.exists(temp_path):
            os.remove(temp_path)

    await smtp_client.quit()

    # 4. Итог
    await call.message.answer(f"✅ Рассылка завершена!\nУспешно отправлено писем: {success_count}")
