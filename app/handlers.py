from pydoc import text
from aiogram import F, Router, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
import app.keyboards as kb
from aiosqlite import connect
import config as cfg
import app.func as func

router = Router()
class reg(StatesGroup):
    message = State()
    number = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    async with connect('database.db') as db:
        async with db.execute('SELECT * FROM Users WHERE telegram_id = ?', (message.from_user.id,)) as cursor:
            result = await cursor.fetchall()
        await db.close()
    if bool(result) == False:

        text, keyb = kb.verif()
        await message.answer(f"Привет! Это бот облоко, чтобы я понял, что бот принадлежит тебе, нужно положить файл ```start.txt``` в папку resorses на компютере, где запущен бот, и ввести в него этот текст ```{text}```\nПосле чего, нажать на кнопку.\nВнимение! Бот чуствителен к пробелам в файле!", reply_markup=keyb, parse_mode="markdown")
    else:
        await message.answer(f"Привет! Это бот облоко, тебе необходимо положить файл в папку resorses на компютере, где запущен бот.\nА дальше воспользоватся командой /upload\n\nЕсли вы хотите загрузить файл обратно на компютер воспользуйтесь /download", reply_markup=kb.start)

@router.callback_query(F.data.startswith("verif_"))
async def verif(callback: CallbackQuery, state: FSMContext):
    text = func.getverif()

    if callback.data.split("_")[-1] == text:
        async with connect('database.db') as db:
            await db.execute(f'INSERT INTO Users (telegram_id, files_in_process, file_ids) VALUES (?,?,?)', (callback.from_user.id, "[]", "[]"))
            await db.commit()
            await db.close()
        func.delete_verif()
        await callback.message.edit_text("Вы успешно прошли проверку! Что хотите сделать?", reply_markup=kb.start)
    else:
        await callback.answer("Бот не увидел нужный файл!", show_alert=True)

@router.callback_query(F.data == "upload")
async def main(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    unloadAvailable = func.unloadAvailable()
    text, keyb = await kb.upload(unloadAvailable, callback.from_user.id)
    await callback.message.answer(text, reply_markup=keyb)

@router.callback_query(F.data.startswith("uploadfile_"))
async def verif(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    file_id = int(callback.data.split("_")[-1])
    files = await func.upload(file_id, callback.from_user.id)
    # for file in files:
    #     await callback.message.answer_document(file)

@router.callback_query(F.data == "load")
async def main(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    loadAvailable = await func.loadAvailable(callback.from_user.id)
    text, keyb = await kb.load_file(loadAvailable.keys())
    await callback.message.answer(text, reply_markup=keyb)

@router.callback_query(F.data.startswith("loadfile_"))
async def verif(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    file_id = int(callback.data.split("_")[-1])
    result = await func.load_file(file_id, callback.from_user.id)
    if result:
        text = "Файл успешно загружен!"
    else:
        text = "Произошла ошибка при загрузки файла!"
    await callback.message.answer(text)

