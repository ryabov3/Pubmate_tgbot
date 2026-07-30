from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from main_menu.create_menu import set_main_menu

from middlewares.middlewares import CachedUserMiddleware

from config.config import load_config

import asyncio

from redis.asyncio import Redis

from lexicon.lexicon import LEXICON

from database.database import Database

from routers import user


async def main():
    config = load_config()

    fsm_redis = Redis(
        host=config.redis.host, port=config.redis.port, db=0, decode_responses=False
    )
    cached_storage = Redis(
        host=config.redis.host, port=config.redis.port, db=1, decode_responses=True
    )

    storage = RedisStorage(redis=fsm_redis)

    bot = Bot(
        token=config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=storage)

    dp.startup.register(set_main_menu)

    dp.workflow_data["cached_storage"] = cached_storage
    dp.workflow_data["lexicon"] = LEXICON
    dp.workflow_data["database"] = Database

    dp.include_router(user.router)

    dp.message.outer_middleware(CachedUserMiddleware())
    dp.callback_query.outer_middleware(CachedUserMiddleware())

    try:
        await dp.start_polling(bot)
    finally:
        await fsm_redis.aclose()
        await cached_storage.aclose()


if __name__ == "__main__":
    asyncio.run(main())
