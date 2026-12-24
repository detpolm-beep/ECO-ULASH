from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import pg
from handlers.start import main_menu_kb

router = Router()


class VolunteerState(StatesGroup):
    skills = State()
    availability = State()


def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )


@router.message(F.text == "🌿 Ko'ngilli bo'lish")
async def vol_start(message: Message, state: FSMContext):
    await state.set_state(VolunteerState.skills)
    await message.answer(
        "🌿 <b>Ko'ngilli bo'lish</b>\n\nQaysi yo'nalishda yordam bera olasiz? (masalan: yetkazib berish, saralash, targ'ibot):",
        reply_markup=cancel_kb(),
    )


@router.message(VolunteerState.skills, F.text == "❌ Bekor qilish")
@router.message(VolunteerState.availability, F.text == "❌ Bekor qilish")
@router.message(Command("cancel"))
async def vol_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=main_menu_kb(message.from_user.id))


@router.message(VolunteerState.skills)
async def vol_skills(message: Message, state: FSMContext):
    await state.update_data(skills=message.text.strip())
    await state.set_state(VolunteerState.availability)
    await message.answer("⏰ Qaysi kunlari/vaqtlarda bo'sh bo'lasiz? (masalan: Shanba-Yakshanba):")


@router.message(VolunteerState.availability)
async def vol_availability(message: Message, state: FSMContext):
    data = await state.get_data()
    avail = message.text.strip()
    uid = message.from_user.id
    async with pg.connect() as db:
        await db.execute(
            "INSERT INTO volunteers (user_id, skills, availability) VALUES (?,?,?) "
            "ON CONFLICT (user_id) DO UPDATE SET skills=EXCLUDED.skills, availability=EXCLUDED.availability",
            (uid, data["skills"], avail),
        )
        await db.commit()
    await state.clear()
    await message.answer(
        "✅ <b>Tabriklaymiz! Siz ko'ngillilar ro'yxatiga qo'shildingiz.</b>",
        reply_markup=main_menu_kb(uid),
    )
