from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from utils.config import ADMIN_IDS
from database import pg

router = Router()


class BroadcastState(StatesGroup):
    waiting_for_message = State()


class DailyTaskState(StatesGroup):
    task_text = State()
    points = State()


class EcoNewsState(StatesGroup):
    waiting_for_news = State()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def admin_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="👥 Foydalanuvchilar")],
            [KeyboardButton(text="🙋‍♀️ Volontyorlar bo'lmoqchilar")],
            [KeyboardButton(text="🎁 Ehsonlar"), KeyboardButton(text="📋 So'rovlar")],
            [KeyboardButton(text="📦 Buyumlar"), KeyboardButton(text="🌿 Ko'ngillilar")],
            [KeyboardButton(text="🎯 Kunlik vazifa qo'shish"), KeyboardButton(text="📢 Eco-Yangilik yuborish")],
            [KeyboardButton(text="📢 Hammaga xabar")],
            [KeyboardButton(text="🏠 Asosiy menyu")],
        ],
        resize_keyboard=True,
    )


@router.message(Command("admin"))
@router.message(F.text == "🛠 Admin panel")
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Sizda admin huquqi yo'q.")
        return
    await state.clear()
    await message.answer("🛠 <b>Admin panel</b>\nKerakli bo'limni tanlang:", reply_markup=admin_menu_kb())


@router.message(F.text == "📊 Statistika")
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute("SELECT COUNT(*) AS c FROM users") as cur:
            users_count = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM donations") as cur:
            donations_count = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM requests") as cur:
            requests_count = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM volunteers") as cur:
            volunteers_count = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM volunteer_applications WHERE status='pending'") as cur:
            pending_apps = (await cur.fetchone())["c"]

    text = (
        "📊 <b>Bot statistikasi</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{users_count}</b>\n"
        f"🎁 Ehsonlar: <b>{donations_count}</b>\n"
        f"📋 So'rovlar: <b>{requests_count}</b>\n"
        f"🌿 Ko'ngillilar: <b>{volunteers_count}</b>\n"
        f"🙋‍♀️ Kutilayotgan arizalar: <b>{pending_apps}</b>"
    )
    await message.answer(text)


@router.message(F.text == "👥 Foydalanuvchilar")
async def admin_users(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT user_id, full_name, username, phone FROM users ORDER BY id DESC LIMIT 15"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("👥 Hozircha foydalanuvchilar yo'q.")
        return
    lines = ["👥 <b>Oxirgi 15 ta foydalanuvchi:</b>\n"]
    for i, r in enumerate(rows, 1):
        name = r["full_name"] or "Nomsiz"
        uname = f"@{r['username']}" if r["username"] else "—"
        phone = r["phone"] or "—"
        lines.append(f"{i}. <b>{name}</b> ({uname}) | <code>{r['user_id']}</code> | {phone}")
    await message.answer("\n".join(lines))


@router.message(F.text.contains("Volontyorlar bo'lmoqchilar"))
async def admin_volunteer_apps(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT id, full_name, phone, location, directions, status FROM volunteer_applications ORDER BY id DESC LIMIT 10"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("🙋‍♀️ Hozircha volontyorlikka arizalar yo'q.")
        return
    lines = ["🙋‍♀️ <b>Volontyor bo'lmoqchilar (oxirgi 10 ta):</b>\n"]
    for r in rows:
        lines.append(
            f"#{r['id']} <b>{r['full_name']}</b>\n"
            f"📍 {r['location']} | 📞 {r['phone']}\n"
            f"🎯 {r['directions']} | Holat: <i>{r['status']}</i>"
        )
    await message.answer("\n\n".join(lines))


@router.message(F.text == "🎁 Ehsonlar")
async def admin_donations(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT id, donor_id, item_name, quantity, description, photo_id, status "
            "FROM donations ORDER BY id DESC LIMIT 10"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("🎁 Hozircha ehsonlar yo'q.")
        return
    for r in rows:
        desc = f"\n📝 {r['description']}" if r["description"] else ""
        caption = (
            f"🎁 <b>Ehson #{r['id']}</b>\n"
            f"📦 <b>{r['item_name']}</b> ({r['quantity']} dona)\n"
            f"👤 Donor ID: <code>{r['donor_id']}</code>\n"
            f"📌 Holat: <i>{r['status']}</i>{desc}"
        )
        if r["photo_id"]:
            await message.answer_photo(photo=r["photo_id"], caption=caption)
        else:
            await message.answer(caption)


@router.message(F.text == "📋 So'rovlar")
async def admin_requests(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT id, user_id, item_name, quantity, description, status FROM requests ORDER BY id DESC LIMIT 15"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("📋 Hozircha so'rovlar yo'q.")
        return
    lines = ["📋 <b>Oxirgi 15 ta so'rov:</b>\n"]
    for r in rows:
        desc = f"\n{r['description']}" if r["description"] else ""
        lines.append(
            f"#{r['id']} <b>{r['item_name']}</b> ({r['quantity']} dona) — "
            f"ID: <code>{r['user_id']}</code> [{r['status']}]{desc}"
        )
    await message.answer("\n\n".join(lines))


@router.message(F.text == "📦 Buyumlar")
async def admin_items(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT id, item_name, quantity, description, photo_id FROM donations WHERE status='pending' ORDER BY id DESC LIMIT 10"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("📦 Hozircha mavjud buyumlar yo'q.")
        return
    for r in rows:
        desc = f"\n📝 {r['description']}" if r["description"] else ""
        caption = f"📦 <b>#{r['id']} {r['item_name']}</b> ({r['quantity']} dona){desc}"
        if r["photo_id"]:
            await message.answer_photo(photo=r["photo_id"], caption=caption)
        else:
            await message.answer(caption)


@router.message(F.text == "🌿 Ko'ngillilar")
async def admin_volunteers(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with pg.connect() as db:
        async with db.execute(
            "SELECT v.user_id, u.full_name, v.skills, v.availability "
            "FROM volunteers v LEFT JOIN users u ON v.user_id = u.user_id "
            "ORDER BY v.id DESC LIMIT 15"
        ) as cur:
            rows = await cur.fetchall()
    if not rows:
        await message.answer("🌿 Hozircha ro'yxatdan o'tgan ko'ngillilar yo'q.")
        return
    lines = ["🌿 <b>Ko'ngillilar ro'yxati:</b>\n"]
    for i, r in enumerate(rows, 1):
        name = r["full_name"] or f"ID {r['user_id']}"
        lines.append(
            f"<b>#{i}</b>\n"
            f"👤 Ism: <b>{name}</b>\n"
            f"🎯 Ko'nikma: {r['skills'] or '—'}\n"
            f"⏰ Vaqt: {r['availability'] or '—'}"
        )
    await message.answer("\n\n".join(lines))


@router.message(F.text == "📢 Hammaga xabar")
async def admin_broadcast_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(BroadcastState.waiting_for_message)
    await message.answer(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing.\n"
        "Bekor qilish uchun /cancel yuboring."
    )


@router.message(BroadcastState.waiting_for_message, Command("cancel"))
async def admin_broadcast_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Xabar yuborish bekor qilindi.", reply_markup=admin_menu_kb())


@router.message(BroadcastState.waiting_for_message)
async def admin_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    async with pg.connect() as db:
        async with db.execute("SELECT user_id FROM users") as cur:
            rows = await cur.fetchall()

    sent, failed = 0, 0
    for r in rows:
        try:
            await message.copy_to(chat_id=r["user_id"])
            sent += 1
        except Exception:
            failed += 1

    await message.answer(
        f"✅ Xabar yuborildi!\nYuborildi: <b>{sent}</b>\nXatolik: <b>{failed}</b>",
        reply_markup=admin_menu_kb(),
    )


@router.message(F.text == "🏠 Asosiy menyu")
async def admin_back_to_main(message: Message, state: FSMContext):
    await state.clear()
    from handlers.start import main_menu_kb
    await message.answer("🏠 Asosiy menyu:", reply_markup=main_menu_kb(message.from_user.id))


async def notify_admins(bot: Bot, text: str, kind: str, item_id: int, photo_id: str = None):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"adm:approve:{kind}:{item_id}"),
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm:reject:{kind}:{item_id}"),
            ]
        ]
    )
    for aid in ADMIN_IDS:
        try:
            if photo_id:
                await bot.send_photo(chat_id=aid, photo=photo_id, caption=text, reply_markup=kb)
            else:
                await bot.send_message(chat_id=aid, text=text, reply_markup=kb)
        except Exception:
            pass


@router.callback_query(F.data.startswith("adm:"))
async def admin_inline_action(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("⛔ Ruxsat yo'q", show_alert=True)
        return
    _, action, kind, raw_id = call.data.split(":")
    item_id = int(raw_id)
    new_status = "approved" if action == "approve" else "rejected"

    table = {"donation": "donations", "request": "requests", "volapp": "volunteer_applications"}.get(kind)
    if not table:
        await call.answer("Noma'lum tur", show_alert=True)
        return

    user_col = "donor_id" if kind == "donation" else "user_id"
    name_col = "full_name" if kind == "volapp" else "item_name"
    async with pg.connect() as db:
        await db.execute(f"UPDATE {table} SET status = ? WHERE id = ?", (new_status, item_id))
        async with db.execute(f"SELECT {user_col} AS uid, {name_col} AS item_name FROM {table} WHERE id = ?", (item_id,)) as cur:
            row = await cur.fetchone()
        if row and action == "approve":
            pts = 15 if kind == "donation" else 5
            await db.execute(
                "UPDATE users SET eco_points = COALESCE(eco_points, 0) + ? WHERE user_id = ?",
                (pts, row["uid"]),
            )
        await db.commit()

    badge = "✅ Tasdiqlandi" if action == "approve" else "❌ Rad etildi"
    if call.message.caption is not None:
        await call.message.edit_caption(caption=f"{call.message.caption}\n\n<b>{badge}</b>")
    else:
        await call.message.edit_text(text=f"{call.message.text}\n\n<b>{badge}</b>")

    if row:
        try:
            msg = (
                f"🎉 Sizning <b>{row['item_name']}</b> (#{item_id}) arizangiz <b>{badge}</b>!"
                + (" (+15 🌱 Eco-ball)" if action == "approve" and kind == "donation" else "")
            )
            await call.bot.send_message(chat_id=row["uid"], text=msg)
        except Exception:
            pass
    await call.answer(badge)


@router.message(F.text == "🎯 Kunlik vazifa qo'shish")
async def admin_daily_task_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(DailyTaskState.task_text)
    await message.answer("🎯 Yangi kunlik Eco-vazifa matnini yozing (bekor qilish: /cancel):")


@router.message(DailyTaskState.task_text, Command("cancel"))
@router.message(DailyTaskState.points, Command("cancel"))
async def admin_daily_task_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=admin_menu_kb())


@router.message(DailyTaskState.task_text)
async def admin_daily_task_text(message: Message, state: FSMContext):
    await state.update_data(task_text=message.text.strip())
    await state.set_state(DailyTaskState.points)
    await message.answer("🌱 Ushbu vazifa uchun nechta Eco-ball berilsin? (masalan: 10):")


@router.message(DailyTaskState.points)
async def admin_daily_task_points(message: Message, state: FSMContext):
    txt = message.text.strip()
    if not txt.isdigit() or int(txt) <= 0:
        await message.answer("❗ Musbat son kiriting (masalan: 10):")
        return
    data = await state.get_data()
    pts = int(txt)
    async with pg.connect() as db:
        await db.execute("INSERT INTO daily_tasks (task_text, points) VALUES (?,?)", (data["task_text"], pts))
        await db.commit()
    await state.clear()
    await message.answer(
        f"✅ <b>Kunlik vazifa saqlandi!</b>\n\n🎯 {data['task_text']}\n🌱 Ball: <b>+{pts}</b>",
        reply_markup=admin_menu_kb(),
    )


@router.message(F.text == "📢 Eco-Yangilik yuborish")
async def admin_eco_news_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(EcoNewsState.waiting_for_news)
    await message.answer("📢 Eco-Yangilik xabarini yuboring (obunachilarga boradi, bekor qilish: /cancel):")


@router.message(EcoNewsState.waiting_for_news, Command("cancel"))
async def admin_eco_news_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=admin_menu_kb())


@router.message(EcoNewsState.waiting_for_news)
async def admin_eco_news_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    async with pg.connect() as db:
        async with db.execute("SELECT user_id FROM users WHERE COALESCE(news_sub, 1) = 1") as cur:
            rows = await cur.fetchall()
    sent, failed = 0, 0
    for r in rows:
        try:
            await message.copy_to(chat_id=r["user_id"])
            sent += 1
        except Exception:
            failed += 1
    await message.answer(
        f"✅ <b>Eco-Yangilik yuborildi!</b>\nObunachilar: <b>{sent}</b>\nXatolik: <b>{failed}</b>",
        reply_markup=admin_menu_kb(),
    )
