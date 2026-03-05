import ast
from pydoc import text
import string
import random
from collections import Counter

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiosqlite import connect

main = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Отменить заявку", callback_data="cancel")]])

start = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Загрузить файл", callback_data="upload")], 
                                              [InlineKeyboardButton(text="Выгрузить файл", callback_data="load")],
                                              [InlineKeyboardButton(text="Добавление аккаунта", callback_data="addAdmin")],
                                              [InlineKeyboardButton(text="Выдать доступ к файлам другому боту(soon..)", callback_data="share")]])
def verif():
    length = 8
    text = ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    return text, InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Проверить", callback_data=f"verif_{text}")]])

async def upload(unloadAvailable, id):
    async with connect('database.db') as db:
        async with db.execute('SELECT files_in_process FROM Users WHERE telegram_id = ?', (id,)) as cursor: #Сделать систему занят/незанят 
            row = await cursor.fetchone()
            result = ast.literal_eval(row[0])
        await db.close()

    
    diss_list = sorted(list((Counter(unloadAvailable) - Counter(result)).elements()))
    print(unloadAvailable)
    print(result)
    print(diss_list)
    if unloadAvailable == []:
        text = "Файлов в папке resorses не найдено!"
    elif unloadAvailable == result:
        text = "Все доступные файлы находятся в процессе загрузки, пожалуйста, подождите."
    else:
        text = "Выбирите доступные для загрузки файлы"
        keyb = []
        for x, i in enumerate(diss_list):
            keyb.append([InlineKeyboardButton(text=i, callback_data=f"uploadfile_{x}")]) #необходимо сделать защину на случай изменения порядка файлов
        keyb = InlineKeyboardMarkup(inline_keyboard=keyb)

    return text, keyb

async def load_file(loadAvailable):
    if loadAvailable == []:
        text = "У вас нет доступных для загрузки файлов!"
    else:
        text = "Выбирите доступные для загрузки файлы"
        keyb = []
        for x, i in enumerate(sorted(loadAvailable)):
            keyb.append([InlineKeyboardButton(text=i, callback_data=f"loadfile_{x}")]) #необходимо сделать защину на случай изменения порядка файлов
        keyb = InlineKeyboardMarkup(inline_keyboard=keyb)

    return text, keyb
