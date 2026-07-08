# handlers_admin.py
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from states import AddCourse
from keyboards import admin_panel_kb, language_kb
from config import ADMIN_IDS

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer("🛠 Панели админ:", reply_markup=admin_panel_kb())


# ---------- ADD COURSE ----------

@router.callback_query(F.data == "admin_add_course")
async def admin_add_course(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AddCourse.name)
    await callback.message.answer("Номи курсро ворид кунед:")
    await callback.answer()


@router.message(AddCourse.name)
async def process_course_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddCourse.price)
    await message.answer("Нархи курсро бо ⭐ (Telegram Stars) ворид кунед, масалан: 500")


@router.message(AddCourse.price)
async def process_course_price(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Лутфан танҳо рақам ворид кунед.")
        return
    await state.update_data(price=int(message.text))
    await state.set_state(AddCourse.channel)
    await message.answer(
        "ID ё username-и каналро ворид кунед (масалан @mychannel ё -1001234567890).\n"
        "⚠️ Бот бояд дар ин канал ҳамчун АДМИН илова шуда бошад."
    )


@router.message(AddCourse.channel)
async def process_course_channel(message: Message, state: FSMContext):
    await state.update_data(channel=message.text.strip())
    await state.set_state(AddCourse.language)
    await message.answer("Забони курсро интихоб кунед:", reply_markup=language_kb())


@router.callback_query(AddCourse.language, F.data.startswith("lang_"))
async def process_course_language(callback: CallbackQuery, state: FSMContext):
    language = callback.data.split("_", 1)[1]
    data = await state.update_data(language=language)

    await db.add_course(
        name=data["name"],
        price=data["price"],
        channel=data["channel"],
        language=data["language"],
    )

    await callback.message.answer(
        f"✅ Курс илова шуд!\n\n"
        f"Ном: {data['name']}\n"
        f"Нарх: {data['price']} ⭐\n"
        f"Канал: {data['channel']}\n"
        f"Забон: {data['language']}"
    )
    await state.clear()
    await callback.answer()


# ---------- LIST USERS ----------

@router.callback_query(F.data == "admin_list_users")
async def admin_list_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    users = await db.get_all_users()
    if not users:
        await callback.message.answer("Ҳанӯз ягон корбар сабти пардохт накардааст.")
        await callback.answer()
        return

    lines = ["📋 Рӯйхати корбарони пардохтакарда:\n"]
    total = 0
    for u in users:
        username = f"@{u['username']}" if u["username"] else "(бе username)"
        lines.append(
            f"👤 {u['full_name']} | {username}\n"
            f"   ID: {u['telegram_id']} | Тел: {u['phone']}\n"
            f"   Курс: {u['course_name']} | Маблағ: {u['amount']} ⭐ | {u['created_at']}\n"
        )
        total += u["amount"]

    lines.append(f"\n💰 Ҳамагӣ харҷ шудааст: {total} ⭐")

    text = "\n".join(lines)
    # Telegram паём то 4096 аломат — агар зиёд шавад, пора-пора мефиристем
    for i in range(0, len(text), 3800):
        await callback.message.answer(text[i:i + 3800])
    await callback.answer()
