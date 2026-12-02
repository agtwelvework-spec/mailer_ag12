import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

# Импортируем наши настройки и функции из других файлов
from config import BOT_TOKEN
from database import init_db
# Импортируем роутеры (обработчики) из папки handlers
from handlers import admin, upload, mailing

# Настраиваем логирование, чтобы видеть ошибки в консоли Render
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

async def main():
    # 1. Инициализация базы данных при запуске
    logger.info("Инициализация базы данных...")
    await init_db()

    # 2. Создаем бота и диспетчер
    # DefaultBotProperties нужен для корректной работы HTML-разметки в сообщениях
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    
    # MemoryStorage хранит состояния (FSM) в оперативной памяти. 
    # Внимание: при перезапуске на Render состояния сбросятся (для рассылки это не критично).
    dp = Dispatcher(storage=MemoryStorage())

    # 3. Подключаем роутеры (наши обработчики)
    # Порядок подключения важен!
    dp.include_router(admin.router)
    dp.include_router(upload.router)
    dp.include_router(mailing.router)

    # 4. Очищаем накопившиеся обновления (чтобы бот не отвечал на старые сообщения при запуске)
    await bot.delete_webhook(drop_pending_updates=True)
    
    logger.info("Бот успешно запущен и готов к работе!")
    
    # 5. Запускаем поллинг (бот начинает слушать сообщения)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")
