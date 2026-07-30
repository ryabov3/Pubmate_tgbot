from aiogram.fsm.state import StatesGroup, State

class FSMStartForm(StatesGroup):
    agree_rules = State()
    choose_gender = State()
    add_name = State()
    add_surname = State()
    add_age = State()
    add_photo = State()
    add_city = State()
    choose_search_gender = State()
    add_drinks = State()
    add_place = State()
    add_communication = State()
    add_tags = State()
    add_bio = State()
    add_price_segment = State()