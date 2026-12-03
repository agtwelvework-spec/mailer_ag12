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

from config import BOT_TOKEN
from database import init_db
from handlers import admin, upload, mailing

WEBHOOK_HOST = os.getenv("RENDER_EXTERNAL_URL", "https://your-app.onrender.com")
WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"
WEB_SERVER_PORT = int(os.getenv("PORT", 8080))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot):
    await bot.set_webhook(WEBHOOK_URL)
    logger.info(f"Вебхук установлен на {WEBHOOK_URL}")

async def main():
    # 1. Инициализация БД в текущем цикле событий
    logger.info("Инициализация базы данных...")
    await init_db()
    logger.info("База данных готова.")

    # 2. Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    # 3. Подключаем роутеры
    dp.include_router(admin.router)
    dp.include_router(upload.router)
    dp.include_router(mailing.router)

    # 4. Регистрируем функцию запуска
    dp.startup.register(on_startup)

    # 5. Создаем веб-приложение aiohttp
    app = web.Application()

    # 6. Настраиваем обработчик вебхука
    webhook_requests_handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)

    # 7. Подключаем диспетчер к веб-приложению
    setup_application(app, dp, bot=bot)

    # 8. Запускаем веб-сервер через AppRunner (асинхронно)
    logger.info(f"Запуск веб-сервера на порту {WEB_SERVER_PORT}...")
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=WEB_SERVER_PORT)
    await site.start()
    
    logger.info("Бот запущен и готов к работе!")
    
    # Держим процесс живым (ждем вечно)
    await asyncio.Event().wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")
