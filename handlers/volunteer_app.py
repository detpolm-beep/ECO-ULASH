from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import pg
from handlers.start import main_menu_kb
from utils.config import ADMIN_IDS

router = Router()


class VolAppState(StatesGroup):
    full_name = State()
    birth_date = State()
    location = State()
    phone = State()
    directions = State()
    motivation = State()


def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )


def phone_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Telefon raqamni yuborish", request_contact=True)],
            [KeyboardButton(text="❌ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


@router.message(F.text == "🙋‍♀️ Volontyor bo'lish")
async def volapp_start(message: Message, state: FSMContext):
    await state.set_state(VolAppState.full_name)
    await message.answer(
        "🙋‍♀️ <b>Volontyorlikka ariza</b>\n\nTo'liq ism-familiyangizni kiriting:",
        reply_markup=cancel_kb(),
    )


@router.message(VolAppState.full_name, F.text == "❌ Bekor qilish")
@router.message(VolAppState.birth_date, F.text == "❌ Bekor qilish")
@router.message(VolAppState.location, F.text == "❌ Bekor qilish")
@router.message(VolAppState.phone, F.text == "❌ Bekor qilish")
@router.message(VolAppState.directions, F.text == "❌ Bekor qilish")
@router.message(VolAppState.motivation, F.text == "❌ Bekor qilish")
@router.message(Command("cancel"))
async def volapp_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("❌ Ariza bekor qilindi.", reply_markup=main_menu_kb(message.from_user.id))


@router.message(VolAppState.full_name)
async def volapp_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text.strip())
    await state.set_state(VolAppState.birth_date)
    await message.answer("🎂 Tug'ilgan sanangizni kiriting (masalan: 15.05.2008):")


@router.message(VolAppState.birth_date)
async def volapp_birth(message: Message, state: FSMContext):
    await state.update_data(birth_date=message.text.strip())
    await state.set_state(VolAppState.location)
    await message.answer("📍 Yashash hududingiz (viloyat, tuman):")


@router.message(VolAppState.location)
async def volapp_loc(message: Message, state: FSMContext):
    await state.update_data(location=message.text.strip())
    await state.set_state(VolAppState.phone)
    await message.answer("📞 Telefon raqamingizni yuboring:", reply_markup=phone_kb())


@router.message(VolAppState.phone)
async def volapp_phone(message: Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text.strip()
    await state.update_data(phone=phone)
    await state.set_state(VolAppState.directions)
    await message.answer("🎯 Qaysi yo'nalishda qatnashmoqchisiz? (masalan: Ekologiya, Xayriya, Media):", reply_markup=cancel_kb())


@router.message(VolAppState.directions)
async def volapp_dir(message: Message, state: FSMContext):
    await state.update_data(directions=message.text.strip())
    await state.set_state(VolAppState.motivation)
    await message.answer("✨ Nima uchun volontyor bo'lmoqchisiz?")


@router.message(VolAppState.motivation)
async def volapp_mot(message: Message, state: FSMContext):
    data = await state.get_data()
    mot = message.text.strip()
    uid = message.from_user.id
    uname = f"@{message.from_user.username}" if message.from_user.username else "—"

    async with pg.connect() as db:
        await db.execute(
            "INSERT INTO volunteer_applications "
            "(user_id, full_name, birth_date, location, phone, telegram_username, "
            "workplace, directions, has_experience, motivation, time_availability) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                uid,
                data["full_name"],
                data["birth_date"],
                data["location"],
                data["phone"],
                uname,
                "Stanford School / O'quvchi",
                data["directions"],
                "Yo'q",
                mot,
                "Bo'sh vaqtda",
            ),
        )
        await db.commit()

    await state.clear()
    await message.answer(
        "✅ <b>Volontyorlikka arizangiz qabul qilindi!</b>\nTez orada adminlarimiz siz bilan bog'lanishadi.",
        reply_markup=main_menu_kb(uid),
    )
    for aid in ADMIN_IDS:
        try:
            await message.bot.send_message(
                chat_id=aid,
                text=(
                    f"🙋‍♀️ <b>Yangi volontyor arizasi!</b>\n\n"
                    f"👤 {data['full_name']} ({uname})\n"
                    f"📍 {data['location']} | 📞 {data['phone']}\n"
                    f"🎯 {data['directions']}\n"
                    f"✨ {mot}"
                ),
            )
        except Exception:
            pass
