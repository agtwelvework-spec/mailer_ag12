import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
# Gmail OAuth файлы будут лежать в корне проекта
CREDENTIALS_FILE = "credentials.json"  # можно не использовать на сервере, если есть token.json
TOKEN_FILE = "token.json"
