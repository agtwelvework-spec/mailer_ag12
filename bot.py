import asyncio
import logging
import os
import sys
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

# Импортируем наши настройки и функции
from config import BOT_TOKEN
from database import init_db
from handlers import admin, upload, mailing

# --- НАСТРОЙКИ ВЕБХУКА ---
# Render автоматически выдает переменную RENDER_EXTERNAL_URL
# Если ее нет (например, при локальном тесте), используем заглушку
WEBHOOK_HOST = os.getenv("RENDER_EXTERNAL_URL", "https://your-app.onrender.com")
WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

# Render передает порт через переменную PORT. Если ее нет, берем 8080.
WEB_SERVER_PORT = int(os.getenv("PORT", 8080))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot):
    # Устанавливаем вебхук при запуске
    await bot.set_webhook(WEBHOOK_URL)
    logger.info(f"Вебхук установлен на {WEBHOOK_URL}")

def main():
    # 1. Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    # 2. Подключаем роутеры
    dp.include_router(admin.router)
    dp.include_router(upload.router)
    dp.include_router(mailing.router)

    # 3. Регистрируем функцию запуска
    dp.startup.register(on_startup)

    # 4. Создаем веб-приложение aiohttp
    app = web.Application()

    # 5. Настраиваем обработчик вебхука
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
    )
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)

    # 6. Подключаем диспетчер к веб-приложению (для обработки событий)
    setup_application(app, dp, bot=bot)

    # 7. Инициализируем БД перед запуском (в отдельном потоке, так как это async)
    # Так как main() синхронный, запускаем init_db через asyncio.run
    asyncio.run(init_db())

    # 8. Запускаем веб-сервер
    logger.info(f"Запуск веб-сервера на порту {WEB_SERVER_PORT}...")
    web.run_app(app, host="0.0.0.0", port=WEB_SERVER_PORT)

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")
