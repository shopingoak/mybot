# states.py
from aiogram.fsm.state import State, StatesGroup


class Registration(StatesGroup):
    full_name = State()
    contact = State()


class AddCourse(StatesGroup):
    name = State()
    price = State()
    channel = State()
    language = State()
