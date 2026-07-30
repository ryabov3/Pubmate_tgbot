from aiogram import Bot
from aiogram.types import BotCommand

from lexicon.lexicon import LEXICON

async def set_main_menu(bot: Bot):
    main_menu_commands = [
        BotCommand(command="/start", description=LEXICON["start_description"]),
        BotCommand(command="/profile", description=LEXICON["profile_description"])
    ]

    await bot.set_my_commands(main_menu_commands)