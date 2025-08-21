from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
import re

import datetime as dt
import database as db


router = Router()


def is_valid(name):
    valid = r'^[A-Za-zА-Яа-яЁё\-]{2,50}$'
    return bool(re.match(valid, name))


class Add(StatesGroup):
    name = State()
    birthday = State()


class Del(StatesGroup):
    friend = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await db.db_start(message.from_user.id)
    await message.answer('Добро пожаловать! Я бот, напоминающий вам про дни рождения ваших друзей;) Введите команду /help для получения списка команд!)')


@router.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer('/help - команда вызова помощника\n/add - добавить нового друга\n/get - получить список ваших друзей\n/del - удалить друга')


@router.message(Command('add'))
async def cmd_add(message: Message, state: FSMContext):
        await state.set_state(Add.name)
        await message.answer('Введите имя вашего нового друга:')


@router.message(Add.name)
async def add_name(message: Message, state: FSMContext):
    if not is_valid(message.text):
        await message.answer('Вы ввели некорректное имя! Попробуйте еще раз: /add')
        await state.clear()
        return

    await state.update_data(name=message.text)
    await state.set_state(Add.birthday)
    await message.answer('Введите дату рождения вашего друга в формате дд.мм.гггг:')


@router.message(Add.birthday)
async def add_birthday(message: Message, state: FSMContext):
    await state.update_data(birthday=message.text)
    data = await state.get_data()
    try:

        try:
            day, month, year = map(int, data['birthday'].split('.'))
            birthday_date = dt.date(year, month, day)
            if birthday_date > dt.date.today():
                await message.answer('Ваш друг из будущего? Такого не может быть!')
                return
            elif birthday_date < dt.date(1800, 1, 1):
                await message.answer('А Ваш друг долгожитель...Боюсь такого не может быть!')
                return
        except ValueError:
            await message.answer('Вы ввели некорректную дату! Используйте дд.мм.гггг!')
            await message.answer('Попробуйте еще раз:/add')
            await state.clear()
            return

        await db.add_friend(message.from_user.id, data['name'], data['birthday'])
        await message.answer(f'Ваш новый друг {data["name"]} добавлен!')
        await state.clear()

    except Exception as e:
        print(f'ошибка в handlers add_birthday: {e}')
        await message.answer('Что-то пошло не так( Попробуйте еще раз: /add')
        await state.clear()
        return


@router.message(Command('get'))
async def cmd_get(message: Message):
    try:
        ls = await db.get_friends(message.from_user.id)
        if ls:
            fr_str = ''
            for index, row in enumerate(ls):
                fr_str += f'{index + 1}. {row[0]} - {row[1]}\n'
            await message.answer('Список ваших друзей:')
            await message.answer(fr_str)
        else:
            await message.answer('У вас нет добавленных друзей!')
    except Exception as e:
        print(f'ошибка в handlers cmd_get: {e}')
        await message.answer('Что-то пошло не так( Попробуйте еще раз: /get')
        return



@router.message(Command('del'))
async def cmd_del(message: Message, state: FSMContext):
    await state.set_state(Del.friend)
    try:
        fl = await db.get_friends(message.from_user.id)
        if fl:
            fl_str = ''
            for index, row in enumerate(fl):
                fl_str += f'{index + 1}. {row[0]} - {row[1]}\n'
            await message.answer('Кого из друзей вы хотите удалить? Отправьте его номер или отправьте /cancel для отмены')
            await message.answer(fl_str)
        else:
            await message.answer('У вас нет добавленных друзей!')
            await state.clear()
            return
    except Exception as e:
        print(f'ошибка в handlers cmd_del: {e}')
        await message.answer('Что-то пошло не так( Попробуйте еще раз: /del')
        await state.clear()
        return

@router.message(Del.friend)
async def del_friend(message: Message, state: FSMContext):
    if message.text == '/cancel':
        await message.answer('Удаление отменено!')
        await state.clear()
        return
    await state.update_data(friend=message.text)
    data = await state.get_data()
    try:
        fl = await db.get_friends(message.from_user.id)
        try:
            index = int(data['friend'])
        except ValueError:
            await message.answer('Вы ввели НЕ число! Нужно ввести порядковый номер вашего друга!')
            await message.answer('Попробуйте еще раз:/del')
            await state.clear()
            return
        if index > len(fl):
            await message.answer('Вы ввели несуществующий номер!')
            await message.answer('Попробуйте еще раз:/del')
            await state.clear()
            return
        await db.del_friend(message.from_user.id, index-1)
        await message.answer(f'Вы удалили друга {fl[index-1][0]}!')
        await state.clear()
    except Exception as e:
        print(f'ошибка в handlers del_friends: {e}')
        await message.answer('Что-то пошло не так( Попробуйте еще раз: /del')
        await state.clear()
        return