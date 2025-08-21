import aiosqlite as sq
import datetime as dt
from aiogram import Bot


async def db_start(tele_id):
    async with sq.connect('brthdybd.db') as db:
        try:
            await db.execute('CREATE TABLE IF NOT EXISTS users('
                             'id INTEGER PRIMARY KEY AUTOINCREMENT, tg_id BIGINT)')
            await db.execute('''
                             CREATE TABLE IF NOT EXISTS friends(
                             id INTEGER PRIMARY KEY AUTOINCREMENT,
                             user_id BIGINT NOT NULL,
                             name TEXT NOT NULL,
                             brthday DATE NOT NULL,
                             FOREIGN KEY (user_id) REFERENCES users (id))
                            ''')
        except Exception as e:
            print(f'ошибка при создание бд в database db_start: {e}')

        cursor = await db.execute('SELECT * FROM users WHERE tg_id = ?', (tele_id,))
        data = await cursor.fetchone()
        if data is not None:
            return

        await db.execute('INSERT INTO users (tg_id) VALUES (?)', (tele_id,))

        await db.commit()


async def add_friend(tele_id, name, brthday):
    async with sq.connect('brthdybd.db') as db:
        cursor = await db.execute('SELECT id FROM users WHERE tg_id = ?', (tele_id,))
        us_data = await cursor.fetchone()
        if not us_data:
            return
        us_id = us_data[0]
        await db.execute('INSERT INTO friends (user_id, name, brthday) VALUES (?, ?, ?)',
                         (us_id, name, brthday))
        await db.commit()


async def get_friends(tele_id):
    async with sq.connect('brthdybd.db') as db:
        cursor = await db.execute('SELECT id FROM users WHERE tg_id = ?', (tele_id,))
        us_data = await cursor.fetchone()
        if not us_data:
            return
        us_id = us_data[0]

        cur = await db.execute('SELECT name, brthday FROM friends WHERE user_id = ?', (us_id,))
        res = await cur.fetchall()
        return res


async def del_friend(tele_id, index):
    async with sq.connect('brthdybd.db') as db:
        cursor = await db.execute('SELECT id FROM users WHERE tg_id = ?', (tele_id,))
        us_data = await cursor.fetchone()
        if not us_data:
            return
        us_id = us_data[0]
        cur = await db.execute('SELECT id FROM friends WHERE user_id = ?', (us_id,))
        res = await cur.fetchall()
        del_index = res[index][0]
        await db.execute('DELETE FROM friends WHERE user_id = ? AND id = ?', (us_id, del_index))
        await db.commit()


async def get_users():
    async with sq.connect('brthdybd.db') as db:
        cursor = await db.execute('SELECT tg_id FROM users')
        users = await cursor.fetchall()
        return [i[0] for i in users]


async def check(tele_id, bot: Bot):
    async with sq.connect('brthdybd.db') as db:
        cursor = await db.execute('SELECT id FROM users WHERE tg_id = ?', (tele_id,))
        us_data = await cursor.fetchone()
        if not us_data:
            return
        us_id = us_data[0]
        cur = await db.execute('SELECT name, brthday FROM friends WHERE user_id = ?', (us_id,))
        res = await cur.fetchall()
        day_now = dt.date.today()
        if res:
            for row in res:
                try:
                    day, month, year = map(int, row[1].split('.'))
                    birthday_date = dt .date(day_now.year, month, day)

                except Exception as e:
                    print(f'ошибка при преобразовании даты рождения в date (database.py): {e}')
                try:
                    if birthday_date < day_now:
                        birthday_date = dt.date(day_now.year + 1, month, day)

                    delta = (birthday_date - day_now).days
                    if delta == 3 or delta == 2:
                        await bot.send_message(tele_id, f'У друга {row[0]} день рождения через {delta} дня!')

                    elif delta == 1:
                        await bot.send_message(tele_id, f'Завтра у друга {row[0]} день рождения!')

                    elif delta == 0:
                        await bot.send_message(tele_id, f'Уже сегодня у друга {row[0]} день рождения!')
                except Exception as e:
                    print(f'ошибка при вычислении разницы дат (database.py) check: {e}')
        else:
            return
