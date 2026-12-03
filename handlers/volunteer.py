from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import add_volunteer, log_event, get_user_lang
from keyboards.main_kb import main_menu, cancel_button
from utils.languages import t

router = Router()


class VolunteerForm(StatesGroup):
    skills = State()
    availability = State()


@router.message(F.text.in_(["🙋 Ko'ngilli bo'lish", "🙋 Стать волонтёром", "🙋 Become a volunteer"]))
async def volunteer_start(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await state.clear()
    await log_event("volunteer_start", message.from_user.id)
    await state.set_state(VolunteerForm.skills)
    await message.answer(t(lang, "volunteer_start"), reply_markup=cancel_button(lang))


@router.message(VolunteerForm.skills)
async def volunteer_skills(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
        return
    await state.update_data(skills=message.text.strip())
    await state.set_state(VolunteerForm.availability)
    await message.answer(t(lang, "volunteer_time"), reply_markup=cancel_button(lang))


@router.message(VolunteerForm.availability)
async def volunteer_availability(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
        return
    data = await state.get_data()
    skills = data.get("skills", "")
    availability = message.text.strip()
    await add_volunteer(message.from_user.id, skills, availability)
    await log_event("volunteer_registered", message.from_user.id)
    await state.clear()
    await message.answer(
        t(lang, "volunteer_done", skills=skills, avail=availability),
        reply_markup=main_menu(lang)
    )
