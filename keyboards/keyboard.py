from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

from math import ceil

from filters.user_filters import SelectedUnderTagsFactory, SelectedUpperTagsFactory, PaginationTagsFactory


def create_inline_kb(
    lexicon: dict[str, str],
    *args,
    width: int = 2,
    **kwargs,
) -> InlineKeyboardMarkup:
    kb_builder = InlineKeyboardBuilder()
    buttons = []

    if args:
        for button in args:
            buttons.append(
                InlineKeyboardButton(text=lexicon[button], callback_data=button)
            )
    else:
        for button, callback_data in kwargs.items():
            buttons.append(
                InlineKeyboardButton(text=lexicon[button], callback_data=callback_data)
            )

    kb_builder.row(*buttons, width=width)

    return kb_builder.as_markup()


def create_upper_tag_kb(user_id: int, user_selected_tag: dict, lexicon: dict[str, str], upper_tags: list[str]):
    kb_builder = InlineKeyboardBuilder()

    for upper_tag in upper_tags:
        is_selected_tags = user_selected_tag[user_id].get(upper_tag, set())

        kb_builder.button(
            text=f"{lexicon["success"]} {lexicon[upper_tag]}" if is_selected_tags else lexicon[upper_tag],
            callback_data=SelectedUpperTagsFactory(tag_category=upper_tag)
        )
    
    kb_builder.adjust(3)

    kb_builder.button(
        text=lexicon["confirmed_tags"],
        callback_data="confirmed_tags"
    )

    kb_builder.adjust(1)

    return kb_builder.as_markup()


def create_under_tag_kb(
    user_id: int,
    user_selected_tags: dict,
    lexicon: dict[str, str],
    callback_category: str,
    page: int = 0,
):
    kb_builder = InlineKeyboardBuilder()

    tags_of_category = lexicon[callback_category]
    TAGS = lexicon["all_tags"][tags_of_category]

    per_page = 5
    total_pages = ceil(len(TAGS) / per_page)

    start_index = page * per_page
    end_index = start_index + per_page
    page_tags = list(TAGS.keys())[start_index:end_index]

    selected_tags = user_selected_tags[user_id].get(callback_category, set())

    for tag_id in page_tags:
        text = (
            f"{lexicon["success"]} {TAGS[tag_id]}"
            if tag_id in selected_tags
            else TAGS[tag_id]
        )

        kb_builder.button(
            text=text,
            callback_data=SelectedUnderTagsFactory(
                tag_category=callback_category, tag_id=tag_id, page=page
            ),
        )

    kb_builder.button(text=lexicon["ready"], callback_data="back_tag_menu")

    kb_builder.adjust(1)

    nav_buttons = []

    if page > 0:
        callback_data_for_back = PaginationTagsFactory(
            tag_category=callback_category, page=page - 1
        ).pack()
    else:
        callback_data_for_back = "ignore"
    
    nav_buttons.append(
        InlineKeyboardButton(
            text=lexicon["back"],
            callback_data=callback_data_for_back,
        )
    )

    nav_buttons.append(
        InlineKeyboardButton(
            text=f"{page + 1} / {total_pages}", callback_data="ignore"
        )
    )

    if page + 1 <= total_pages:
        callback_data_for_next = PaginationTagsFactory(
            tag_category=callback_category, page=page + 1
        ).pack()
    else:
        callback_data_for_next = "ignore"

    nav_buttons.append(
        InlineKeyboardButton(
            text=lexicon["next"],
            callback_data=callback_data_for_next,
        )
    )

    kb_builder.row(*nav_buttons, width=3)

    return kb_builder.as_markup()
