import json

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class CachedUserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        cached_storage = data.get("cached_storage")
        database = data.get("database")
        user_obj = data.get("event_from_user")

        user_id = user_obj.id

        raw_data = await cached_storage.get(f"user:{user_id}")
        if raw_data:
            user_data = json.loads(raw_data)
        else:
            user = await database.get_user_data(user_id)

            if user:
                user_data = user.to_dict()

                await cached_storage.set(
                    f"user:{user_id}",
                    json.dumps(user_data, ensure_ascii=False),
                    ex=60 * 60 * 24,
                )
            else:
                user_data = None

        data["user_data"] = user_data

        return await handler(event, data)
