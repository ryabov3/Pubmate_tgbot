from dataclasses import dataclass
from environs import Env


@dataclass
class Database:
    db_name: str
    db_password: str
    db_user: str
    db_host: str
    db_port: str


@dataclass
class Redis:
    host: str
    port: str


@dataclass
class Config:
    bot_token: str
    db: Database
    redis: Redis


def load_config() -> Config:
    env = Env()
    env.read_env(".env", override=True)

    return Config(
        bot_token=env("BOT_TOKEN"),
        db=Database(
            db_name=env("MYSQL_DATABASE"),
            db_user=env("MYSQL_USER"),
            db_password=env("MYSQL_PASSWORD"),
            db_host=env("DB_HOST"),
            db_port=env("DB_PORT"),
        ),
        redis=Redis(host=env("REDIS_HOST"), port=env("REDIS_PORT")),
    )
