import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# Данные для отправки почты
SMTP_EMAIL = os.getenv("SMTP_EMAIL")       # Твой email (например, mybeats@gmail.com)
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD") # Пароль приложения (16 символов)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com") # Сервер (по умолчанию Gmail)
SMTP_PORT = int(os.getenv("SMTP_PORT", 465)) # Порт (465 для SSL)
