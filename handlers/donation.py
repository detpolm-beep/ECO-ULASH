from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import add_donation, log_event, get_user_lang
from keyboards.main_kb import main_menu, cancel_button, confirm_kb
from utils.languages import t

router = Router()


class DonationForm(StatesGroup):
    item_name = State()
    quantity = State()
    description = State()
    confirm = State()


@router.message(F.text.in_(["♻️ Ehson qilish", "♻️ Пожертвовать", "♻️ Donate"]))
async def donation_start(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await log_event("donation_start", message.from_user.id)
    await state.set_state(DonationForm.item_name)
    await message.answer(t(lang, "donate_start"), reply_markup=cancel_button(lang))


@router.message(DonationForm.item_name)
async def donation_item(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
        return
    await state.update_data(item_name=message.text.strip())
    await state.set_state(DonationForm.quantity)
    await message.answer(t(lang, "donate_quantity"), reply_markup=cancel_button(lang))


@router.message(DonationForm.quantity)
async def donation_quantity(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
        return
    if not message.text.isdigit():
        await message.answer(t(lang, "only_numbers"))
        return
    await state.update_data(quantity=int(message.text))
    await state.set_state(DonationForm.description)
    await message.answer(t(lang, "donate_desc"), reply_markup=cancel_button(lang))


@router.message(DonationForm.description)
async def donation_description(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
        return
    data = await state.get_data()
    desc = "" if message.text.lower() in ("yo'q", "нет", "none", "-") else message.text.strip()
    await state.update_data(description=desc)
    await state.set_state(DonationForm.confirm)
    await message.answer(
        t(lang, "donate_confirm",
          item=data["item_name"],
          qty=data["quantity"],
          desc=desc or "—"),
        reply_markup=confirm_kb("donation", lang)
    )


@router.message(DonationForm.confirm)
async def donation_text_fallback(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))


@router.callback_query(F.data == "confirm_donation")
async def donation_confirmed(callback: CallbackQuery, state: FSMContext):
    lang = await get_user_lang(callback.from_user.id) or "uz"
    data = await state.get_data()
    await state.clear()
    await add_donation(
        donor_id=callback.from_user.id,
        item_name=data.get("item_name", ""),
        quantity=data.get("quantity", 1),
        description=data.get("description", "")
    )
    await log_event("donation_completed", callback.from_user.id, data.get("item_name"))
    await callback.message.edit_text(t(lang, "donate_done"))
    await callback.message.answer(t(lang, "main_menu") + ":", reply_markup=main_menu(lang))
    await callback.answer()


@router.callback_query(F.data == "cancel_donation")
async def donation_cancelled(callback: CallbackQuery, state: FSMContext):
    lang = await get_user_lang(callback.from_user.id) or "uz"
    await state.clear()
    await callback.message.edit_text(t(lang, "donate_cancelled"))
    await callback.message.answer(t(lang, "main_menu") + ":", reply_markup=main_menu(lang))
    await callback.answer()
