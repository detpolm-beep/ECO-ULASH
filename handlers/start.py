import os
import math
from datetime import date
from aiogram import Router, F
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
    InputMediaPhoto,
)

from database import pg
from database.db import add_user
from utils.config import ADMIN_IDS

router = Router()

ECO_POINTS_LOCATIONS = [
    {"name": "Stanford School Eco-punkti", "lat": 41.0725, "lon": 71.8253, "addr": "Namangan viloyati, Chortoq tumani, Stanford School"},
]


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main_menu_kb(user_id: int) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text="🎁 Ehson qilish"), KeyboardButton(text="📋 So'rov yuborish")],
        [KeyboardButton(text="📦 Buyumlar"), KeyboardButton(text="🌿 Ko'ngilli bo'lish")],
        [KeyboardButton(text="🙋‍♀️ Volontyor bo'lish")],
        [KeyboardButton(text="📊 Mening statistikam"), KeyboardButton(text="🏆 Reyting")],
        [KeyboardButton(text="🎯 Kunlik Eco-Vazifa"), KeyboardButton(text="🤝 Eco-Do'st")],
        [KeyboardButton(text="💬 Taklif qutisi"), KeyboardButton(text="📢 Eco-Yangiliklar")],
        [KeyboardButton(text="📍 Eco-punktlar"), KeyboardButton(text="💡 Bu g'oyaning egalari")],
        [KeyboardButton(text="📖 Yaratuvchilar Book")],
    ]
    if user_id in ADMIN_IDS:
        rows.append([KeyboardButton(text="🛠 Admin panel")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


@router.message(F.text == "💡 Bu g'oyaning egalari")
async def show_idea_owners(message: Message):
    text = (
        "💡 <b>EcoUlash — G'oya egalari</b>\n\n"
        "1️⃣ <b>Bekzod Turg'unovich</b>\n"
        "🏫 <i>Stanford School direktori</i>\n"
        "🌱 <i>EcoUlash g'oyasi egasi</i>\n"
        "Ta'lim va ekologik madaniyatni uyg'unlashtirib, yoshlar orasida "
        "xayriya, qayta foydalanish va ko'ngillilik harakatini rivojlantirish "
        "tashabbuskori.\n\n"
        "2️⃣ <b>Dilraboxon</b>\n"
        "👑 <i>Stanford School prezidenti</i>\n"
        "🌱 <i>EcoUlash g'oyasi egasi</i>\n"
        "Maktab jamoasi va ko'ngillilarni birlashtirib, ijtimoiy-ekologik "
        "loyihalarni amaliyotga tatbiq etish hamda jamiyatda ijobiy o'zgarish "
        "yaratish yo'lida faoliyat yuritib kelmoqda."
    )
    photo_path = os.path.join("assets", "bekzod.jpg")
    if os.path.exists(photo_path):
        await message.answer_photo(photo=FSInputFile(photo_path), caption=text)
    else:
        await message.answer(text)


@router.message(F.text == "🏆 Reyting")
async def show_leaderboard(message: Message):
    async with pg.connect() as db:
        async with db.execute(
            "SELECT full_name, COALESCE(eco_points, 0) AS pts "
            "FROM users ORDER BY pts DESC, id ASC LIMIT 10"
        ) as cur:
            rows = await cur.fetchall()

    if not rows:
        await message.answer("🏆 Hozircha reyting bo'sh.")
        return

    lines = [
        "🏆 <b>Top-10 Eco-faollar reytingi</b>",
        "_____________________________\n",
    ]
    medals = ["🥇", "🥈", "🥉"]
    for i, r in enumerate(rows, 1):
        prefix = medals[i - 1] if i <= 3 else f"<b>{i}.</b>"
        name = r["full_name"] or "Foydalanuvchi"
        lines.append(f"{prefix} {name} — <b>{r['pts']}</b> 🌱")
    lines.append("\n_____________________________")
    lines.append("💡 <i>Ehson qiling va kunlik vazifalarni bajaring!</i>")
    await message.answer("\n".join(lines))


@router.message(F.text == "📍 Eco-punktlar")
async def show_eco_points(message: Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Eng yaqin punktni topish", request_location=True)],
            [KeyboardButton(text="🏠 Asosiy menyu")],
        ],
        resize_keyboard=True,
    )
    lines = ["📍 <b>Eco-punktlarimiz:</b>\n"]
    for p in ECO_POINTS_LOCATIONS:
        lines.append(f"• <b>{p['name']}</b>\n  {p['addr']}")
    lines.append("\nEng yaqin punktni aniqlash uchun lokatsiyangizni yuboring:")
    await message.answer("\n".join(lines), reply_markup=kb)


@router.message(F.location)
async def nearest_eco_point(message: Message):
    lat = message.location.latitude
    lon = message.location.longitude
    nearest = min(ECO_POINTS_LOCATIONS, key=lambda p: _haversine(lat, lon, p["lat"], p["lon"]))
    dist = _haversine(lat, lon, nearest["lat"], nearest["lon"])
    await message.answer(
        f"📍 <b>Sizga eng yaqin Eco-punkt:</b>\n\n"
        f"🏢 <b>{nearest['name']}</b>\n"
        f"📌 {nearest['addr']}\n"
        f"📏 Masofa: ~<b>{dist:.1f} km</b>",
        reply_markup=main_menu_kb(message.from_user.id),
    )
    await message.answer_location(latitude=nearest["lat"], longitude=nearest["lon"])


CREATORS_BOOK = [
    {"img": "1.jpg", "name": "Mashhura Baxodirova", "role": "EcoUlash jamoasi a'zosi — loyiha rivojiga o'z hissasini qo'shgan."},
    {"img": "2.jpg", "name": "EcoUlash jamoasi a'zosi", "role": "Loyihaning faol ishtirokchisi va qo'llab-quvvatlovchisi."},
    {"img": "3.jpg", "name": "Hursandbek", "role": "Volontyorlar bilan muloqot va EcoUlash veb-saytiga hissa qo'shuvchi."},
    {"img": "4.jpg", "name": "Dilraboxon", "role": "Stanford School prezidenti — EcoUlash asosiy g'oya egasi."},
    {"img": "5.jpg", "name": "EcoUlash jamoasi a'zosi", "role": "Tashkiliy va ijodiy jarayonlarda faol ishtirokchi."},
    {"img": "6.jpg", "name": "EcoUlash jamoasi a'zosi", "role": "Loyiha rivojiga hissa qo'shgan faol a'zo."},
    {"img": "7.jpg", "name": "Temur", "role": "EcoUlash asosiy veb-sayt yaratuvchisi."},
    {"img": "8.jpg", "name": "EcoUlash jamoasi a'zosi", "role": "Loyiha targ'iboti va rivojlanishiga hissa qo'shgan ishtirokchi."},
    {"img": "9.jpg", "name": "EcoUlash jamoasi a'zosi", "role": "EcoUlash jamoasining faol a'zosi."},
    {"img": "10.jpg", "name": "Tohirbek", "role": "EcoUlash main bot yaratuvchisi!"},
]


def _book_kb(idx: int) -> InlineKeyboardMarkup:
    total = len(CREATORS_BOOK)
    prev_idx = (idx - 1) % total
    next_idx = (idx + 1) % total
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"book:{prev_idx}"),
                InlineKeyboardButton(text=f"{idx + 1} / {total}", callback_data="book:noop"),
                InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"book:{next_idx}"),
            ]
        ]
    )


def _book_caption(idx: int) -> str:
    item = CREATORS_BOOK[idx]
    return (
        f"📖 <b>Yaratuvchilar Book ({idx + 1}/{len(CREATORS_BOOK)})</b>\n\n"
        f"👤 <b>{item['name']}</b>\n"
        f"✨ {item['role']}"
    )


@router.message(F.text == "📖 Yaratuvchilar Book")
async def show_creators_book(message: Message):
    idx = 0
    path = os.path.join("assets", "creators", CREATORS_BOOK[idx]["img"])
    await message.answer_photo(
        photo=FSInputFile(path),
        caption=_book_caption(idx),
        reply_markup=_book_kb(idx),
    )


@router.callback_query(F.data.startswith("book:"))
async def flip_creators_book(call: CallbackQuery):
    val = call.data.split(":")[1]
    if val == "noop":
        await call.answer()
        return
    idx = int(val)
    path = os.path.join("assets", "creators", CREATORS_BOOK[idx]["img"])
    await call.message.edit_media(
        media=InputMediaPhoto(media=FSInputFile(path), caption=_book_caption(idx)),
        reply_markup=_book_kb(idx),
    )
    await call.answer()


# ── Eco-Do'st (Referral) ─────────────────────────────────────────────────────
@router.message(F.text == "🤝 Eco-Do'st")
async def eco_friend_referral(message: Message):
    uid = message.from_user.id
    me = await message.bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{uid}"
    async with pg.connect() as db:
        async with db.execute("SELECT COUNT(*) AS c FROM users WHERE referred_by = ?", (uid,)) as cur:
            row = await cur.fetchone()
    invited = row["c"] if row else 0
    earned = invited * 10
    await message.answer(
        "🤝 <b>Eco-Do'st dasturi</b>\n"
        "_____________________________\n\n"
        f"👥 Taklif qilgan do'stlaringiz: <b>{invited} ta</b>\n"
        f"🌱 Ulardan olingan ball: <b>+{earned}</b>\n\n"
        "Har bir yangi do'stingiz uchun <b>+10 🌱 Eco-ball</b> olasiz!\n\n"
        f"🔗 Sizning shaxsiy havolangiz:\n<code>{link}</code>"
    )


# ── Kunlik Eco-Vazifa ────────────────────────────────────────────────────────
DAILY_CHALLENGES = [
    "Bugun plastik paket o'rniga mato sumka ishlating.",
    "Uydagi keraksiz 1 ta buyumni ehson qilish uchun ajrating.",
    "Chiroq va suvni keraksiz vaqtda o'chirib qo'ying.",
    "Bugun plastik butilka o'rniga ko'p martalik idishdan foydalaning.",
    "1 ta do'stingizga EcoUlash haqida aytib bering.",
]


@router.message(F.text == "🎯 Kunlik Eco-Vazifa")
async def daily_challenge(message: Message):
    async with pg.connect() as db:
        async with db.execute("SELECT task_text, points FROM daily_tasks ORDER BY id DESC LIMIT 1") as cur:
            row = await cur.fetchone()
    if row:
        task_text, pts = row["task_text"], row["points"]
    else:
        today_idx = date.today().toordinal() % len(DAILY_CHALLENGES)
        task_text, pts = DAILY_CHALLENGES[today_idx], 5
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=f"✅ Bajardim (+{pts} 🌱)", callback_data=f"challenge:done:{pts}")]]
    )
    await message.answer(
        f"🎯 <b>Bugungi Eco-Vazifa:</b>\n\n🌱 <i>{task_text}</i>",
        reply_markup=kb,
    )


@router.callback_query(F.data.startswith("challenge:done"))
async def daily_challenge_done(call: CallbackQuery):
    uid = call.from_user.id
    parts = call.data.split(":")
    pts = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 5
    today_str = date.today().isoformat()
    async with pg.connect() as db:
        async with db.execute("SELECT last_challenge_date FROM users WHERE user_id = ?", (uid,)) as cur:
            row = await cur.fetchone()
        if row and row["last_challenge_date"] == today_str:
            await call.answer("⏳ Bugungi vazifani allaqachon bajargansiz!", show_alert=True)
            return
        await db.execute(
            "UPDATE users SET eco_points = COALESCE(eco_points, 0) + ?, last_challenge_date = ? WHERE user_id = ?",
            (pts, today_str, uid),
        )
        await db.commit()
    await call.answer(f"🎉 +{pts} 🌱 Eco-ball qo'shildi!", show_alert=True)
    await call.message.edit_text(f"{call.message.text}\n\n✅ <b>Bajarildi (+{pts} 🌱)</b>")


# ── Anonim Taklif qutisi ─────────────────────────────────────────────────────
class FeedbackState(StatesGroup):
    waiting = State()


@router.message(F.text == "💬 Taklif qutisi")
async def feedback_start(message: Message, state: FSMContext):
    await state.set_state(FeedbackState.waiting)
    await message.answer(
        "💬 <b>Anonim taklif va fikrlar qutisi</b>\n\n"
        "Fikr yoki taklifingizni yozing (ismingiz adminga ko'rinmaydi).\n"
        "Bekor qilish: /cancel"
    )


@router.message(FeedbackState.waiting, F.text == "/cancel")
async def feedback_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=main_menu_kb(message.from_user.id))


@router.message(FeedbackState.waiting)
async def feedback_send(message: Message, state: FSMContext):
    await state.clear()
    for aid in ADMIN_IDS:
        try:
            await message.bot.send_message(
                chat_id=aid,
                text=f"💬 <b>Yangi anonim taklif:</b>\n\n{message.text}",
            )
        except Exception:
            pass
    await message.answer("✅ Taklifingiz anonim tarzda adminga yuborildi!", reply_markup=main_menu_kb(message.from_user.id))


# ── Eco-Yangiliklar obunasi ──────────────────────────────────────────────────
@router.message(F.text == "📢 Eco-Yangiliklar")
async def news_sub_menu(message: Message):
    uid = message.from_user.id
    async with pg.connect() as db:
        async with db.execute("SELECT COALESCE(news_sub, 1) AS sub FROM users WHERE user_id = ?", (uid,)) as cur:
            row = await cur.fetchone()
    is_sub = bool(row["sub"]) if row else True
    status = "🔔 Yoqilgan" if is_sub else "🔕 O'chirilgan"
    btn_text = "🔕 Obunani o'chirish" if is_sub else "🔔 Obuna bo'lish"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=btn_text, callback_data="news:toggle")]]
    )
    await message.answer(
        f"📢 <b>Eco-Yangiliklar obunasi</b>\n\nHolat: <b>{status}</b>\n"
        "Ekologik aksiyalar va shanbaliklar haqida xabardor bo'lib turing.",
        reply_markup=kb,
    )


@router.callback_query(F.data == "news:toggle")
async def news_sub_toggle(call: CallbackQuery):
    uid = call.from_user.id
    async with pg.connect() as db:
        async with db.execute("SELECT COALESCE(news_sub, 1) AS sub FROM users WHERE user_id = ?", (uid,)) as cur:
            row = await cur.fetchone()
        new_val = 0 if (row and row["sub"]) else 1
        await db.execute("UPDATE users SET news_sub = ? WHERE user_id = ?", (new_val, uid))
        await db.commit()
    status = "🔔 Yoqildi" if new_val else "🔕 O'chirildi"
    await call.answer(f"Eco-Yangiliklar: {status}", show_alert=True)
    await call.message.edit_text(f"📢 <b>Eco-Yangiliklar obunasi</b>\n\nHolat: <b>{status}</b>")


@router.message(CommandStart())
async def cmd_start(message: Message):
    u = message.from_user
    await add_user(u.id, u.username or "", u.full_name or "")
    await message.answer(
        f"🌿 <b>Assalomu alaykum, {u.full_name}!</b>\n"
        "_____________________________\n\n"
        "<b>EcoUlash</b> — ijtimoiy-ekologik botiga xush kelibsiz!\n"
        "✨ <i>«Bir buyum — ikki karra foyda!»</i>\n\n"
        "Kerakli bo'limni tanlang 👇",
        reply_markup=main_menu_kb(u.id),
    )
