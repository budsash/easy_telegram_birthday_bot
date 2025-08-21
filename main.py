import asyncio
from aiogram import Bot, Dispatcher

from settings import TOKEN
from handlers import router
import database as db


bot = Bot(token=TOKEN)
dp = Dispatcher()


async def check_users_bd():
    while True:
        try:
            users = await db.get_users()
            for us_id in users:
                await db.check(us_id, bot)
            await asyncio.sleep(14400)
        except Exception as e:
            print(f'ошибка в main.py (def check_users_bd), {e}')
            await asyncio.sleep(3600)


async def main():
    dp.include_router(router)

    asyncio.create_task(check_users_bd())
    await dp.start_polling(bot)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Exit')

