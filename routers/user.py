from aiogram import F, Router
from aiogram.filters import CommandStart, StateFilter
from aiogram.types import Message, CallbackQuery, PhotoSize
from aiogram.fsm.state import default_state
from aiogram.fsm.context import FSMContext

import json
from redis.asyncio import Redis

from states.states import FSMStartForm

from keyboards.keyboard import (
    create_inline_kb,
    create_under_tag_kb,
    create_upper_tag_kb,
)

from database.database import Database

from filters.user_filters import (
    SelectedUnderTagsFactory,
    SelectedUpperTagsFactory,
    PaginationTagsFactory,
)

router = Router()

user_selected_tags = {}


@router.message(CommandStart(), StateFilter(default_state))
async def process_start_default(
    message: Message, lexicon: dict[str, str], state: FSMContext, user_data: dict | None
):
    if user_data is None:
        await message.answer(
            text=lexicon["user_agreement"],
            reply_markup=create_inline_kb(
                lexicon, width=2, success="agreement_yes", cancel="cancel_agreement"
            ),
        )

        await state.set_state(FSMStartForm.agree_rules)
    else:
        await message.answer(
            text=lexicon["already_completed_start"]
        )


@router.message(CommandStart(), StateFilter(FSMStartForm.agree_rules))
async def warning_start(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_user_agreement"])


@router.callback_query(StateFilter(FSMStartForm.agree_rules), F.data == "agreement_yes")
async def process_agreement(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    await state.update_data(id=callback.from_user.id)
    await state.update_data(username=callback.from_user.username)
    await state.update_data(language_code=callback.from_user.language_code)

    await callback.message.delete()
    await callback.message.answer(
        text=lexicon["choose_gender"],
        reply_markup=create_inline_kb(
            lexicon, width=2, male="choose_gender_male", female="choose_gender_female"
        ),
    )

    await state.set_state(FSMStartForm.choose_gender)


@router.callback_query(
    StateFilter(FSMStartForm.agree_rules), F.data == "cancel_agreement"
)
async def process_cancel_agreement(callback: CallbackQuery, lexicon: dict[str, str]):
    await callback.message.answer(
        text=lexicon["warning_user_agreement"],
        reply_markup=create_inline_kb(
            lexicon, width=2, success="agreement_yes", cancel="cancel_agreement"
        ),
    )
    await callback.answer()


@router.callback_query(
    StateFilter(FSMStartForm.choose_gender), F.data.startswith("choose_gender")
)
async def process_choose_gender(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    gender = callback.data.split("choose_gender_")[1]

    await state.update_data(gender=gender)

    await callback.message.delete()
    await callback.message.answer(text=lexicon["add_name"])
    await callback.answer()

    await state.set_state(FSMStartForm.add_name)


@router.message(StateFilter(FSMStartForm.add_name), ~F.text.isdigit(), F.text.istitle())
async def process_add_name(
    message: Message, lexicon: dict[str, str], state: FSMContext
):
    await state.update_data(name=message.text)

    await message.answer(text=lexicon["add_surname"])

    await state.set_state(FSMStartForm.add_surname)


@router.message(StateFilter(FSMStartForm.add_name))
async def warning_add_name(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_name"])


@router.message(
    StateFilter(FSMStartForm.add_surname), ~F.text.isdigit(), F.text.istitle()
)
async def process_add_surname(
    message: Message, lexicon: dict[str, str], state: FSMContext
):
    await state.update_data(surname=message.text)

    await message.answer(text=lexicon["add_age"])

    await state.set_state(FSMStartForm.add_age)


@router.message(StateFilter(FSMStartForm.add_surname))
async def warning_add_surname(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_surname"])


@router.message(
    StateFilter(FSMStartForm.add_age),
    F.text.isdigit(),
    lambda msg: 18 <= int(msg.text) <= 120,
)
async def process_add_age(message: Message, lexicon: dict[str, str], state: FSMContext):
    await state.update_data(age=int(message.text))

    await message.answer(text=lexicon["add_photo"])

    await state.set_state(FSMStartForm.add_photo)


@router.message(StateFilter(FSMStartForm.add_age))
async def warning_age(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_age"])


@router.message(StateFilter(FSMStartForm.add_photo), F.photo[-1].as_("largest_photo"))
async def process_add_photo(
    message: Message,
    lexicon: dict[str, str],
    state: FSMContext,
    largest_photo: PhotoSize,
):
    await state.update_data(
        photo_unique_id=largest_photo.file_unique_id, photo_id=largest_photo.file_id
    )

    await message.answer(text=lexicon["add_city"])

    await state.set_state(FSMStartForm.add_city)


@router.message(StateFilter(FSMStartForm.add_photo))
async def warning_photo(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_photo"])


@router.message(StateFilter(FSMStartForm.add_city), ~F.text.isdigit(), F.text.istitle())
async def process_add_city(
    message: Message, lexicon: dict[str, str], state: FSMContext
):
    await state.update_data(city=message.text)

    await message.answer(
        text=lexicon["choose_search_gender"],
        reply_markup=create_inline_kb(
            lexicon,
            width=2,
            male="search_gender_male",
            female="search_gender_female",
            any="search_gender_any",
        ),
    )

    await state.set_state(FSMStartForm.choose_search_gender)


@router.message(StateFilter(FSMStartForm.add_city))
async def warning_add_city(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_city"])


@router.callback_query(
    StateFilter(FSMStartForm.choose_search_gender), F.data.startswith("search_gender")
)
async def process_search_gender(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    await callback.answer()

    search_gender = callback.data.split("_")[-1]
    await state.update_data(search_gender=search_gender)

    await callback.message.delete()
    await callback.message.answer(
        text=lexicon["add_drinks"],
        reply_markup=create_inline_kb(
            lexicon, "beer", "cocktails", "wine", "spirits", "non_alcoholic", width=3
        ),
    )

    await state.set_state(FSMStartForm.add_drinks)


@router.callback_query(
    StateFilter(FSMStartForm.add_drinks),
    F.data.in_(["beer", "cocktails", "wine", "spirits", "non_alcoholic"]),
)
async def process_add_drinks(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    await callback.answer()

    await state.update_data(favourite_drinks=callback.data)

    await callback.message.delete()
    await callback.message.answer(
        text=lexicon["add_place"],
        reply_markup=create_inline_kb(
            lexicon,
            "pubs",
            "cocktail_bars",
            "wine_lounge",
            "party_clubs",
            "gastro_bistro",
        ),
    )

    await state.set_state(FSMStartForm.add_place)


@router.callback_query(
    StateFilter(FSMStartForm.add_place),
    F.data.in_(
        ["pubs", "cocktail_bars", "wine_lounge", "party_clubs", "gastro_bistro"]
    ),
)
async def process_add_place(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    await callback.answer()

    await state.update_data(favourite_places=callback.data)

    await callback.message.delete()
    await callback.message.answer(
        text=lexicon["add_communication"],
        reply_markup=create_inline_kb(
            lexicon, "heart_to_heart", "fun_party", "networking", "hobbies", "dating"
        ),
    )

    await state.set_state(FSMStartForm.add_communication)


@router.callback_query(
    StateFilter(FSMStartForm.add_communication),
    F.data.in_(
        [
            "heart_to_heart",
            "fun_party",
            "networking",
            "hobbies",
            "dating",
        ]
    ),
)
async def process_add_communication(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    await callback.answer()

    await state.update_data(communication=callback.data)

    if callback.from_user.id not in user_selected_tags:
        user_selected_tags[callback.from_user.id] = {}

    await callback.message.delete()
    await callback.message.answer(
        text=lexicon["add_tags"],
        reply_markup=create_upper_tag_kb(
            user_id=callback.from_user.id,
            user_selected_tag=user_selected_tags,
            lexicon=lexicon,
            upper_tags=[
                "tech_business",
                "pop_culture",
                "music",
                "sports",
                "creativity_science",
                "travel_lifestyle",
                "entertainment",
            ],
        ),
    )

    await state.set_state(FSMStartForm.add_tags)


@router.callback_query(
    StateFilter(FSMStartForm.add_tags), SelectedUpperTagsFactory.filter()
)
async def process_add_tags(
    callback: CallbackQuery,
    callback_data: SelectedUpperTagsFactory,
    lexicon: dict[str, str],
):
    await callback.answer()

    user_id = callback.from_user.id
    callback_category = callback_data.tag_category

    if callback_category not in user_selected_tags[user_id]:
        user_selected_tags[user_id][callback_category] = set()

    await callback.message.edit_text(
        text=lexicon["choose_under_tag_category"],
        reply_markup=create_under_tag_kb(
            user_id,
            user_selected_tags,
            lexicon,
            callback_category=callback_category,
        ),
    )


@router.callback_query(
    StateFilter(FSMStartForm.add_tags), SelectedUnderTagsFactory.filter()
)
async def process_choose_under_tags(
    callback: CallbackQuery,
    callback_data: SelectedUnderTagsFactory,
    lexicon: dict[str, str],
):
    await callback.answer()

    user_id = callback.from_user.id
    callback_category = callback_data.tag_category

    if callback_data.tag_id in user_selected_tags[user_id][callback_category]:
        user_selected_tags[user_id][callback_category].remove(callback_data.tag_id)
    else:
        user_selected_tags[user_id][callback_category].add(callback_data.tag_id)

    await callback.message.edit_reply_markup(
        reply_markup=create_under_tag_kb(
            user_id,
            user_selected_tags,
            lexicon,
            callback_category,
            page=callback_data.page,
        )
    )

@router.callback_query(StateFilter(FSMStartForm.add_tags), F.data == "back_tag_menu")
async def process_back_tag_menu(callback: CallbackQuery, lexicon: dict[str, str]):
    await callback.answer()

    await callback.message.edit_text(
        text=lexicon["add_tags"],
        reply_markup=create_upper_tag_kb(
            user_id=callback.from_user.id,
            user_selected_tag=user_selected_tags,
            lexicon=lexicon,
            upper_tags=[
                "tech_business",
                "pop_culture",
                "music",
                "sports",
                "creativity_science",
                "travel_lifestyle",
                "entertainment",
            ],
        ),
    )

@router.callback_query(
    StateFilter(FSMStartForm.add_tags), PaginationTagsFactory.filter()
)
async def process_pagination_under_tags(
    callback: CallbackQuery,
    callback_data: PaginationTagsFactory,
    lexicon: dict[str, str],
):
    await callback.answer()

    await callback.message.edit_reply_markup(
        reply_markup=create_under_tag_kb(
            callback.from_user.id,
            user_selected_tags,
            lexicon,
            callback_data.tag_category,
            page=callback_data.page,
        )
    )


@router.callback_query(StateFilter(FSMStartForm.add_tags), F.data == "confirmed_tags")
async def process_confirmed_tags(
    callback: CallbackQuery, lexicon: dict[str, str], state: FSMContext
):
    if user_selected_tags.get(callback.from_user.id):
        await callback.answer()

        tags = {
            category: list(tags_set)
            for category, tags_set in user_selected_tags[callback.from_user.id].items()
        }
        await state.update_data(tags=tags)

        await callback.message.delete()
        await callback.message.answer(text=lexicon["add_bio"])

        await state.set_state(FSMStartForm.add_bio)
    else:
        await callback.answer(text=lexicon["warning_tags"], show_alert=True)


@router.message(StateFilter(FSMStartForm.add_bio), lambda msg: len(msg.text) <= 100)
async def process_add_bio(message: Message, lexicon: dict[str, str], state: FSMContext):
    await state.update_data(bio=message.text)

    await message.answer(
        text=lexicon["choose_price_segment"],
        reply_markup=create_inline_kb(
            lexicon, "low_budget", "medium_budget", "high_budget", width=3
        ),
    )

    await state.set_state(FSMStartForm.add_price_segment)


@router.message(StateFilter(FSMStartForm.add_bio))
async def warning_bio(message: Message, lexicon: dict[str, str]):
    await message.answer(text=lexicon["warning_bio"])


@router.callback_query(
    StateFilter(FSMStartForm.add_price_segment), F.data.endswith("_budget")
)
async def process_search_gender(
    callback: CallbackQuery,
    lexicon: dict[str, str],
    state: FSMContext,
    database: Database,
):
    await callback.answer()

    price_segment = callback.data.split("_")[0]
    await state.update_data(price_segment=price_segment)

    await callback.message.delete()
    await callback.message.answer(text=lexicon["final_start"])

    await database.insert_user_data(user_data=await state.get_data())

    await state.clear()


@router.callback_query(F.data == "ignore")
async def process_ignore(callback: CallbackQuery):
    await callback.answer()
