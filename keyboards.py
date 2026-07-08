# keyboards.py
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
)
from config import LANGUAGES


def courses_kb(courses: list):
    buttons = [
        [InlineKeyboardButton(
            text=f"{c['name']} — {c['price']} ⭐",
            callback_data=f"course_{c['id']}"
        )]
        for c in courses
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def contact_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Рақами телефон", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def remove_kb():
    return ReplyKeyboardRemove()


def pay_kb(course_id: int, price: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💳 Оплатить {price} ⭐", pay=True)]
    ])


# ---------- ADMIN ----------

def admin_panel_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Илова кардани курс", callback_data="admin_add_course")],
        [InlineKeyboardButton(text="📋 Рӯйхати корбарон", callback_data="admin_list_users")],
    ])


def language_kb():
    buttons = [[InlineKeyboardButton(text=lang, callback_data=f"lang_{lang}")] for lang in LANGUAGES]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
