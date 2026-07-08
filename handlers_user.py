# handlers_user.py
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.fsm.context import FSMContext

import database as db
from states import Registration
from keyboards import courses_kb, contact_kb, remove_kb, pay_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    courses = await db.get_courses()
    if not courses:
        await message.answer("к сожлением курс недоступен .")
        return
    await message.answer(
        "добро пожаловат ! 👋\nвыбиерти курс :",
        reply_markup=courses_kb(courses),
    )


@router.callback_query(F.data.startswith("course_"))
async def process_course_selection(callback: CallbackQuery, state: FSMContext):
    course_id = int(callback.data.split("_")[1])
    course = await db.get_course_by_id(course_id)
    if not course:
        await callback.answer("курс болще нету.", show_alert=True)
        return

    await state.update_data(course_id=course_id)
    await state.set_state(Registration.full_name)
    await callback.message.answer("ведите имя и фамиля :")
    await callback.answer()


@router.message(Registration.full_name)
async def process_full_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)
    await state.set_state(Registration.contact)
    await message.answer(
        "номер телефон пажаста :",
        reply_markup=contact_kb(),
    )


@router.message(Registration.contact, F.contact)
async def process_contact(message: Message, state: FSMContext, bot: Bot):
    phone = message.contact.phone_number
    data = await state.update_data(phone=phone)

    course = await db.get_course_by_id(data["course_id"])
    if not course:
        await message.answer("ощибка : курс не наидены .", reply_markup=remove_kb())
        await state.clear()
        return

    await message.answer(
        f"Курс: {course['name']}\nНарх: {course['price']} ⭐\n\n"
        f"для оплата вибираите кнопкаи оплатит:",
        reply_markup=remove_kb(),
    )

    await bot.send_invoice(
        chat_id=message.chat.id,
        title=course["name"],
        description=f"доступы с курсе «{course['name']}»",
        payload=f"course_{course['id']}",
        currency="XTR",  # Telegram Stars
        prices=[LabeledPrice(label=course["name"], amount=course["price"])],
        provider_token="",  # барои Stars холӣ мемонад
        reply_markup=pay_kb(course["id"], course["price"]),
    )


@router.message(Registration.contact)
async def process_contact_invalid(message: Message):
    await message.answer("зажимаи кнопка '📱  телефон.")


@router.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def process_successful_payment(message: Message, state: FSMContext, bot: Bot):
    payment = message.successful_payment
    course_id = int(payment.invoice_payload.split("_")[1])
    course = await db.get_course_by_id(course_id)
    data = await state.get_data()

    full_name = data.get("full_name", "")
    phone = data.get("phone", "")

    await db.add_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username or "",
        full_name=full_name,
        phone=phone,
        course_id=course_id,
        course_name=course["name"] if course else "",
        amount=payment.total_amount,
    )

    invite_text = ""
    if course and course.get("channel"):
        try:
            link = await bot.create_chat_invite_link(
                chat_id=course["channel"], member_limit=1
            )
            invite_text = f"\n\nсылку пригалешниям канла :\n{link.invite_link}"
        except Exception:
            invite_text = (
                "\n\n⚠️ Бот наметавонад линки канали худкор созад "
                "(мутмаин шавед, ки бот дар канал админ аст). "
                "Лутфан бо админ тамос гиред."
            )

    await message.answer(
        f"✅ поздрвляю опалта успешно  !\n в проити в курс  «{course['name']}» ."
        f"{invite_text}"
    )
    await state.clear()
