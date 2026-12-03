from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from database.db import get_stats, log_event, get_user_lang
from keyboards.main_kb import main_menu
from utils.languages import t

router = Router()


@router.message(F.text.in_(["📊 Statistika", "📊 Статистика", "📊 Statistics"]))
@router.message(Command("stats"))
async def stats_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await log_event("view_stats", message.from_user.id)
    s = await get_stats()
    await message.answer(
        t(lang, "stats",
          total_users=s["total_users"],
          new_today=s["new_users_today"],
          donations=s["total_donations"],
          pending_don=s["pending_donations"],
          requests=s["total_requests"],
          pending_req=s["pending_requests"],
          volunteers=s["total_volunteers"]),
        reply_markup=main_menu(lang)
    )
