from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import (
    BigInteger,
    String,
    Enum as SQLEnum,
    DateTime,
    Integer,
    ForeignKey,
    Boolean,
    JSON
)

from database.enums import (
    Gender,
    Action,
    PriceSegment,
    TypeDrink,
    TypePlaces,
    TypeCommunication,
)

import datetime
from enum import Enum


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[BigInteger] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    surname: Mapped[str] = mapped_column(String(50), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    photo_id: Mapped[str] = mapped_column(String(200), nullable=False)
    photo_unique_id: Mapped[str] = mapped_column(String(200), nullable=False)
    gender: Mapped[Gender] = mapped_column(SQLEnum(Gender), nullable=False)
    search_gender: Mapped[Gender] = mapped_column(SQLEnum(Gender), nullable=False)
    favourite_drinks: Mapped[TypeDrink] = mapped_column(
        SQLEnum(TypeDrink), nullable=False
    )
    favourite_places: Mapped[TypePlaces] = mapped_column(
        SQLEnum(TypePlaces), nullable=False
    )
    communication: Mapped[TypeCommunication] = mapped_column(
        SQLEnum(TypeCommunication), nullable=False
    )
    tags: Mapped[JSON] = mapped_column(JSON, nullable=False, default=dict)
    bio: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[tuple] = mapped_column(String(50), nullable=False)
    price_segment: Mapped[PriceSegment] = mapped_column(
        SQLEnum(PriceSegment), nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    language_code: Mapped[str] = mapped_column(String(3), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now()
    )

    def to_dict(self) -> dict:
        data = self.__dict__.copy()
        data.pop("_sa_instance_state", None)

        for key, value in data.items():
            if isinstance(value, Enum):
                data[key] = value.value
        
            elif isinstance(value, datetime.datetime):
                    data[key] = value.isoformat()

        return data


class Drink(Base):
    __tablename__ = "drinks"

    id: Mapped[BigInteger] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)


class UserDrink(Base):
    __tablename__ = "user_drinks"

    user_id: Mapped[BigInteger] = mapped_column(
        BigInteger, ForeignKey("users.id"), primary_key=True
    )
    drink_id: Mapped[BigInteger] = mapped_column(
        BigInteger, ForeignKey("drinks.id"), primary_key=True
    )


class Swipe(Base):
    __tablename__ = "swipes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    from_user_id: Mapped[BigInteger] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    to_user_id: Mapped[BigInteger] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    action: Mapped[Action] = mapped_column(SQLEnum(Action), nullable=False)
    is_match: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now()
    )
