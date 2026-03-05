import ast
import calendar as cl
import datetime as dt
import math
from config import token
from aiogram import F, Router, Bot
from typing import Counter
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiosqlite import connect
import os
from aiogram.types import Message, FSInputFile, input_file
from json import load
def getverif():
    try:
        with open("resorses/start.txt", "r") as file:
            text = file.read()
    except: text = ""
    return text
def delete_verif():
    os.remove("resorses/start.txt")

def unloadAvailable():
    return os.listdir('resorses')

async def loadAvailable(id):
    async with connect('database.db') as db:
        async with db.execute('SELECT file_ids FROM Users WHERE telegram_id = ?', (id,)) as cursor:
            row = await cursor.fetchone()
            if row is not None:
                result = load(row[0])
    return result


async def upload(id, user):
    async with connect('database.db') as db:
        async with db.execute('SELECT files_in_process FROM Users WHERE telegram_id = ?', (id,)) as cursor:
            row = await cursor.fetchone()
            if row is not None:
                result = ast.literal_eval(row[0])
        await db.close()
    try:
        diss_list = sorted(list((Counter((unloadAvailable())) - Counter(result)).elements()))
    except: diss_list = sorted(unloadAvailable())

    file_name = diss_list[id]
    size = os.path.getsize(f'resorses/{file_name}')

    chunks = []
    if size > 1.5 * 1024 * 1024 :
        split = 1
        while True:
            if size / split > 1.5 * 1024 * 1024 :
                split += 1
            else: break

        part_size = math.ceil(size / split)
        with open(f'resorses/{file_name}', 'rb') as f:
            for i in range(split):
                chunk = f.read(part_size)
                if not chunk:
                    break

                with open("resorses/temp", "wb") as fpart:
                    fpart.write(chunk)
                    chunk = FSInputFile("resorses/temp")
                    print("Начало загрузки")
                    async with connect('database.db') as db:
                        async with db.execute('SELECT files_in_process FROM Users WHERE telegram_id = ?', (user,)) as cursor:
                            row = await cursor.fetchone()
                            if row is not None:
                                result = ast.literal_eval(row[0])                                
                                result.append(file_name)
                        await db.execute(f'UPDATE Users SET files_in_process = ? WHERE telegram_id = ?', (result, user,))
                        await db.commit()

                    message_id = await Bot.send_document(self=Bot(token=token), chat_id=user, document=chunk)
                    async with connect('database.db') as db:
                        async with db.execute('SELECT files_in_process FROM Users WHERE telegram_id = ?', (user,)) as cursor:
                            row = await cursor.fetchone()
                            if row is not None:
                                result = ast.literal_eval(row[0])
                                diss_list = sorted(list((Counter(result) - Counter([file_name])).elements()))
                        await db.execute(f'UPDATE Users SET files_in_process = ? WHERE telegram_id = ?', (f"[{diss_list}]", user))

                        async with db.execute('SELECT file_ids FROM Users WHERE telegram_id = ?', (user,)) as cursor:
                            row = await cursor.fetchone()
                            if row is not None:
                                result = load(row[0])
                                result[file_name].append({i: message_id.document.file_id})
                        await db.execute(f'UPDATE Users SET file_ids = ? WHERE telegram_id = ?', (f"{result}", user))
                        await db.commit()

                    chunks.append(chunk)
                    print(f"Часть {i+1} из {split} добавлена в очередь на отправку")
                os.remove("resorses/temp")
    else: chunks.append(FSInputFile(f'resorses/{file_name}'))
    print(chunks)
    return chunks

async def load_file(file_id, id):
    bot = Bot(token=token)
    files = await loadAvailable(id)
    try: 
        file = files.keys()[file_id]
        file_id = files[file]
    except: return False
    with open(f"resorses/{file}", "ab") as f:
        for key, filename in file_id.items():
            message = await bot.get_file(file_id=filename)
            print("Скачивание")
            await bot.download_file(file_path=message.file_path, destination=f"resorses/{file}_temp")
            print("Скачивание успех")
            with open(f"resorses/{file}_temp", "rb") as ftemp:
                f.write(ftemp.read())
            os.remove(f"resorses/{file}_temp")
    return True
