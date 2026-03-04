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
                    await Bot.send_document(self=Bot(token=token), chat_id=user, document=chunk)
                    chunks.append(chunk)
                    print(f"Часть {i+1} из {split} добавлена в очередь на отправку")
                os.remove("resorses/temp")
    else: chunks.append(FSInputFile(f'resorses/{file_name}'))
    print(chunks)
    return chunks