from database.models import User, UserDrink, Drink, Swipe
from database.enums import (
    PriceSegment,
    Gender,
    TypeCommunication,
    TypeDrink,
    TypePlaces,
)

from sqlalchemy import insert, update, delete, select

from database.engine import get_db_session


class Database:
    @staticmethod
    async def insert_user_data(user_data: dict):
        async with get_db_session() as session:
            new_user: User = User(
                id=user_data["id"],
                username=user_data["username"],
                name=user_data["name"],
                surname=user_data["surname"],
                age=user_data["age"],
                photo_id=user_data["photo_id"],
                photo_unique_id=user_data["photo_unique_id"],
                gender=Gender(user_data["gender"]),
                search_gender=Gender(user_data["gender"]),
                favourite_drinks=TypeDrink(user_data["favourite_drinks"]),
                favourite_places=TypePlaces(user_data["favourite_places"]),
                communication=TypeCommunication(user_data["communication"]),
                tags=user_data["tags"],
                bio=user_data["bio"],
                city=user_data["city"],
                price_segment=PriceSegment(user_data["price_segment"]),
                language_code=user_data["language_code"],
            )

            session.add(new_user)

    @staticmethod
    async def get_user_data(user_id: int):
        async with get_db_session() as session:
            stmt = select(User).where(User.id == user_id)

            return await session.scalar(stmt)
