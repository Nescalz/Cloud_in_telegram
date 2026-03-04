import asyncio
from aiogram import Bot, Dispatcher, F
from sqlite3 import connect
from config import token

from app.handlers import router

connectdb = connect("database.db")
cursor = connectdb.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id TEXT NOT NULL,
    files_in_process TEXT,
    file_ids TEXT
)
''')

# cursor.execute('''
# CREATE TABLE IF NOT EXISTS Data (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     id_Users TEXT NOT NULL,
#     data TEXT
# )
# ''')

connectdb.commit()
connectdb.close()

async def main():
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("off")
