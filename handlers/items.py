from aiogram import Router, F
from aiogram.types import Message

from database.db import get_donations, log_event, get_user_lang
from keyboards.main_kb import main_menu
from utils.languages import t

router = Router()


@router.message(F.text.in_(["📦 Mavjud buyumlar", "📦 Доступные вещи", "📦 Available items"]))
async def items_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await log_event("view_items", message.from_user.id)
    donations = await get_donations(status="pending")

    if not donations:
        await message.answer(t(lang, "items_empty"), reply_markup=main_menu(lang))
        return

    text = t(lang, "items_list")
    for i, item in enumerate(donations[:20], 1):
        item_name = item[2]
        quantity = item[3]
        description = item[4] or ""
        created_at = str(item[5])[:10] if item[5] else ""
        text += f"{i}. 📦 <b>{item_name}</b>\n   🔢 {quantity}\n"
        if description:
            text += f"   📝 {description}\n"
        text += f"   📅 {created_at}\n\n"

    if len(donations) > 20:
        text += f"\n<i>+{len(donations) - 20}</i>"

    await message.answer(text, reply_markup=main_menu(lang))
