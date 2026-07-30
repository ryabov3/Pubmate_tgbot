from aiogram.filters import BaseFilter
from aiogram.filters.callback_data import CallbackData

class SelectedUnderTagsFactory(CallbackData, prefix="under_tags"):
    tag_category: str
    tag_id: str
    page: int

class SelectedUpperTagsFactory(CallbackData, prefix="upper_tags"):
    tag_category: str

class PaginationTagsFactory(CallbackData, prefix="pag"):
    tag_category: str
    page: int