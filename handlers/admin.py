from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram import Bot

from database.db import (
    get_stats, get_all_users, get_all_active_user_ids,
    get_donations, get_requests, get_all_volunteers, log_event, get_user_lang
)
from keyboards.main_kb import admin_menu, main_menu, broadcast_target_kb, confirm_kb
from utils.config import ADMIN_IDS

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


class BroadcastForm(StatesGroup):
    target = State()
    message_text = State()
    confirm = State()


@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q!")
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    stats = await get_stats()
    await message.answer(
        f"⚙️ <b>Admin Panel</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"♻️ Ehsonlar: <b>{stats['total_donations']}</b>\n"
        f"🤲 So'rovlar: <b>{stats['total_requests']}</b>\n"
        f"🙋 Ko'ngillilar: <b>{stats['total_volunteers']}</b>",
        reply_markup=admin_menu(lang)
    )


@router.message(F.text == "📊 Statistika")
async def admin_stats(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    stats = await get_stats()
    await message.answer(
        f"📊 <b>Statistika</b>\n\n"
        f"👥 Jami: <b>{stats['total_users']}</b>\n"
        f"🆕 Bugun: <b>{stats['new_users_today']}</b>\n\n"
        f"♻️ Ehsonlar: <b>{stats['total_donations']}</b>\n"
        f"⏳ Kutayotgan: <b>{stats['pending_donations']}</b>\n\n"
        f"🤲 So'rovlar: <b>{stats['total_requests']}</b>\n"
        f"⏳ Kutayotgan: <b>{stats['pending_requests']}</b>\n\n"
        f"🙋 Ko'ngillilar: <b>{stats['total_volunteers']}</b>",
        reply_markup=admin_menu(lang) if is_admin(message.from_user.id) else main_menu(lang)
    )


@router.message(F.text == "👥 Foydalanuvchilar")
async def admin_users(message: Message):
    if not is_admin(message.from_user.id):
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    users = await get_all_users()
    if not users:
        await message.answer("Foydalanuvchilar yo'q.", reply_markup=admin_menu(lang))
        return
    lines = [f"👥 Foydalanuvchilar: {len(users)} ta\n"]
    for i, row in enumerate(users[:30], 1):
        uid, uname, fname, phone, birth_date, age = row
        un = f"@{uname}" if uname else "-"
        ph = phone if phone else "-"
        bd = birth_date if birth_date else "-"
        ag = str(age) if age else "-"
        lines.append(f"{i}. {fname} | {ph} | {bd} | {ag} yosh | {un}")
    if len(users) > 30:
        lines.append(f"...va yana {len(users) - 30} ta")
    await message.answer("\n".join(lines), reply_markup=admin_menu(lang))


@router.message(F.text == "📝 Ro'yxatdan o'tganlar")
async def admin_registered(message: Message):
    if not is_admin(message.from_user.id):
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    users = await get_all_users()
    registered = [u for u in users if u[3]]
    if not registered:
        await message.answer("Ro'yxatdan o'tganlar yo'q.", reply_markup=admin_menu(lang))
        return
    lines = [f"📝 Ro'yxatdan o'tganlar: {len(registered)} ta\n"]
    for i, row in enumerate(registered[:30], 1):
        uid, uname, fname, phone, birth_date, age = row
        un = f"@{uname}" if uname else "-"
        bd = birth_date if birth_date else "-"
        ag = str(age) if age else "-"
        lines.append(f"{i}. {fname} | {phone} | {bd} | {ag} yosh | {un}")
    if len(registered) > 30:
        lines.append(f"...va yana {len(registered) - 30} ta")
    await message.answer("\n".join(lines), reply_markup=admin_menu(lang))


@router.message(F.text == "🎁 Ehsonlar")
async def admin_donations(message: Message):
    if not is_admin(message.from_user.id):
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    donations = await get_donations()
    if not donations:
        await message.answer("Ehsonlar yo'q.", reply_markup=admin_menu(lang))
        return
    lines = [f"🎁 Ehsonlar: {len(donations)} ta\n"]
    for i, d in enumerate(donations[:20], 1):
        lines.append(f"{i}. {d[2]} — {d[3]} dona | {d[5]}")
    await message.answer("\n".join(lines), reply_markup=admin_menu(lang))


@router.message(F.text == "📋 So'rovlar")
async def admin_requests(message: Message):
    if not is_admin(message.from_user.id):
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    requests = await get_requests()
    if not requests:
        await message.answer("So'rovlar yo'q.", reply_markup=admin_menu(lang))
        return
    lines = [f"📋 So'rovlar: {len(requests)} ta\n"]
    for i, r in enumerate(requests[:20], 1):
        lines.append(f"{i}. {r[2]} — {r[3]} dona | {r[5]}")
    await message.answer("\n".join(lines), reply_markup=admin_menu(lang))


@router.message(F.text == "Kongillilar royxati")
async def admin_volunteers(message: Message):
    if not is_admin(message.from_user.id):
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    volunteers = await get_all_volunteers()
    if not volunteers:
        await message.answer("Ko'ngillilar yo'q.", reply_markup=admin_menu(lang))
        return
    lines = [f"🙋 Ko'ngillilar: {len(volunteers)} ta\n"]
    for i, v in enumerate(volunteers, 1):
        uid, fname, phone, skills, avail = v
        nomalum = "Noma'lum"
        lines.append(f"{i}. {fname or nomalum}\n   📱 {phone or '-'}\n   💪 {skills}\n   ⏰ {avail}\n")
    await message.answer("\n".join(lines), reply_markup=admin_menu(lang))


# ── BROADCAST ─────────────────────────────────────────────────────────────────

@router.message(F.text == "📢 Xabar yuborish")
async def broadcast_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(BroadcastForm.target)
    await message.answer("Kimga yubormoqchisiz?", reply_markup=broadcast_target_kb())


@router.callback_query(F.data.startswith("broadcast_"))
async def broadcast_target_selected(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q!")
        return
    target = callback.data.replace("broadcast_", "")
    if target == "cancel":
        await state.clear()
        await callback.message.edit_text("❌ Bekor qilindi.")
        lang = await get_user_lang(callback.from_user.id) or "uz"
        await callback.message.answer("Admin panel:", reply_markup=admin_menu(lang))
        await callback.answer()
        return
    await state.update_data(target=target)
    await state.set_state(BroadcastForm.message_text)
    await callback.message.edit_text("📝 Xabar matnini kiriting:")
    await callback.answer()


@router.message(BroadcastForm.message_text)
async def broadcast_message(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(message_text=message.text or message.caption or "")
    data = await state.get_data()
    target_text = "Hamma" if data["target"] == "all" else "Ko'ngillilar"
    await state.set_state(BroadcastForm.confirm)
    lang = await get_user_lang(message.from_user.id) or "uz"
    await message.answer(
        f"Kimga: {target_text}\n\nMatn:\n{message.text}\n\nTasdiqlaysizmi?",
        reply_markup=confirm_kb("broadcast", lang)
    )


@router.callback_query(F.data == "confirm_broadcast")
async def broadcast_confirmed(callback: CallbackQuery, state: FSMContext, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q!")
        return
    data = await state.get_data()
    await state.clear()
    text = data.get("message_text", "")
    user_ids = await get_all_active_user_ids()
    await callback.message.edit_text(f"⏳ Yuborilmoqda... 0/{len(user_ids)}")
    sent = 0
    failed = 0
    for uid in user_ids:
        try:
            await bot.send_message(chat_id=uid, text=f"📢 EcoUlash:\n\n{text}")
            sent += 1
        except Exception:
            failed += 1
    await log_event("broadcast", callback.from_user.id, f"sent={sent}")
    lang = await get_user_lang(callback.from_user.id) or "uz"
    await callback.message.answer(
        f"✅ Yuborildi!\n✅ Muvaffaqiyatli: {sent}\n❌ Xato: {failed}",
        reply_markup=admin_menu(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "cancel_broadcast")
async def broadcast_cancelled(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.")
    lang = await get_user_lang(callback.from_user.id) or "uz"
    await callback.message.answer("Admin panel:", reply_markup=admin_menu(lang))
    await callback.answer()


@router.message(Command("import_ids"))
async def import_ids(message: Message):
    """Admin: /import_ids 123 456 789 — qo'lda foydalanuvchi ID'larini bazaga qo'shish."""
    if not is_admin(message.from_user.id):
        return
    import re
    from database.db import add_user
    text = (message.text or "").partition(" ")[2]
    ids = sorted({int(x) for x in re.findall(r"\d{5,15}", text)})
    if not ids:
        await message.answer("Foydalanish: /import_ids 111111111 222222222 ...")
        return
    for uid in ids:
        await add_user(uid, None, None)
    await message.answer("✅ {} ta ID qo'shildi (mavjudlari o'zgarmadi).".format(len(ids)))
