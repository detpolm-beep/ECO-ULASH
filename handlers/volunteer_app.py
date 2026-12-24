from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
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
    workplace = State()
    directions = State()
    has_experience = State()
    time_availability = State()
    languages = State()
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
        "🌿 <b>«Eco Ulash» Volontyorlar Qabuli Anketasi</b>\n\n"
        "Assalomu alaykum! «Eco Ulash» (ecoulash.uz) ijtimoiy-ekologik "
        "loyihasi jamoasiga qo'shilish istagida ekanligingizdan xursandmiz!\n\n"
        "📋 Saralash bosqichidan o'tish uchun quyidagi savollarga aniq va samimiy javob bering.\n\n"
        "✅ Saralangan nomzodlar bilan tez orada bog'lanamiz!\n"
        "_____________________________\n\n"
        "<b>1-bo'lim: Shaxsiy ma'lumotlar</b>\n\n"
        "👤 Ism va familiyangiz:",
        reply_markup=cancel_kb(),
    )


@router.message(VolAppState.full_name, F.text == "❌ Bekor qilish")
@router.message(VolAppState.birth_date, F.text == "❌ Bekor qilish")
@router.message(VolAppState.location, F.text == "❌ Bekor qilish")
@router.message(VolAppState.phone, F.text == "❌ Bekor qilish")
@router.message(VolAppState.workplace, F.text == "❌ Bekor qilish")
@router.message(VolAppState.directions, F.text == "❌ Bekor qilish")
@router.message(VolAppState.has_experience, F.text == "❌ Bekor qilish")
@router.message(VolAppState.time_availability, F.text == "❌ Bekor qilish")
@router.message(VolAppState.languages, F.text == "❌ Bekor qilish")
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
    await message.answer("🏛 Hududingiz (viloyat, shahar/tuman):")


@router.message(VolAppState.location)
async def volapp_loc(message: Message, state: FSMContext):
    await state.update_data(location=message.text.strip())
    await state.set_state(VolAppState.phone)
    await message.answer("📱 Telefon raqamingizni yuboring:", reply_markup=phone_kb())


@router.message(VolAppState.phone)
async def volapp_phone(message: Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text.strip()
    await state.update_data(phone=phone)
    await state.set_state(VolAppState.workplace)
    await message.answer("🏫 Ish yoki o'qish joyingiz:", reply_markup=cancel_kb())


@router.message(VolAppState.workplace)
async def volapp_workplace(message: Message, state: FSMContext):
    await state.update_data(workplace=message.text.strip())
    await state.set_state(VolAppState.directions)
    await message.answer("🎯 Yo'nalishlar (masalan: Media va SMM, Ekologiya, Xayriya):")


@router.message(VolAppState.directions)
async def volapp_dir(message: Message, state: FSMContext):
    await state.update_data(directions=message.text.strip())
    await state.set_state(VolAppState.has_experience)
    await message.answer("✅ Volontyorlik tajribangiz bormi? (masalan: Ha, tajribam bor / Yo'q):")


@router.message(VolAppState.has_experience)
async def volapp_exp(message: Message, state: FSMContext):
    await state.update_data(has_experience=message.text.strip())
    await state.set_state(VolAppState.time_availability)
    await message.answer("⏰ Haftada qancha vaqt ajrata olasiz? (masalan: 8+ soat):")


@router.message(VolAppState.time_availability)
async def volapp_time(message: Message, state: FSMContext):
    await state.update_data(time_availability=message.text.strip())
    await state.set_state(VolAppState.languages)
    await message.answer("🌐 Qaysi tillarni bilasiz? (masalan: O'zbek tili, Ingliz tili, Rus tili):")


@router.message(VolAppState.languages)
async def volapp_lang(message: Message, state: FSMContext):
    await state.update_data(languages=message.text.strip())
    await state.set_state(VolAppState.motivation)
    await message.answer("💡 Motivatsiya (Nima uchun Eco Ulash jamoasiga qo'shilmoqchisiz?):")


@router.message(VolAppState.motivation)
async def volapp_mot(message: Message, state: FSMContext):
    data = await state.get_data()
    mot = message.text.strip()
    uid = message.from_user.id
    uname = f"@{message.from_user.username}" if message.from_user.username else "—"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    async with pg.connect() as db:
        await db.execute(
            "INSERT INTO volunteer_applications "
            "(user_id, full_name, birth_date, location, phone, telegram_username, "
            "workplace, directions, has_experience, motivation, time_availability, languages) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                uid,
                data["full_name"],
                data["birth_date"],
                data["location"],
                data["phone"],
                uname,
                data["workplace"],
                data["directions"],
                data["has_experience"],
                mot,
                data["time_availability"],
                data["languages"],
            ),
        )
        async with db.execute(
            "SELECT id FROM volunteer_applications WHERE user_id=? ORDER BY id DESC LIMIT 1",
            (uid,),
        ) as cur:
            row = await cur.fetchone()
        await db.commit()

    app_id = row["id"] if row else 1
    await state.clear()

    await message.answer(
        "✅ <b>Anketa muvaffaqiyatli yuborildi!</b>\n"
        "_____________________________\n\n"
        "📋 <b>Sizning ma'lumotlaringiz:</b>\n\n"
        f"👤 Ism: {data['full_name']}\n"
        f"🎂 Tug'ilgan sana: {data['birth_date']}\n"
        f"🏛 Hudud: {data['location']}\n"
        f"📱 Telefon: {data['phone']}\n"
        f"💬 Telegram: {uname}\n"
        f"🏫 Ish/O'quv joyi: {data['workplace']}\n\n"
        f"🎯 Yo'nalishlar: {data['directions']}\n"
        f"⏰ Vaqt: {data['time_availability']}\n"
        f"🌐 Tillar: {data['languages']}\n"
        "_____________________________\n\n"
        "🔔 <b>Saralash natijasi haqida tez orada xabar beramiz!</b>\n\n"
        "Rahmat! 🌿",
        reply_markup=main_menu_kb(uid),
    )

    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Qabul qilish", callback_data=f"adm:approve:volapp:{app_id}"),
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm:reject:volapp:{app_id}"),
            ]
        ]
    )
    admin_text = (
        f"⏳ <b>Anketa #{app_id}</b>\n\n"
        f"👤 Ism: {data['full_name']}\n"
        f"🎂 Tug'ilgan sana: {data['birth_date']}\n"
        f"🏛 Hudud: {data['location']}\n"
        f"📱 Telefon: {data['phone']}\n"
        f"💬 Telegram: {uname}\n"
        f"🏫 Ish joyi: {data['workplace']}\n"
        f"🎯 Yo'nalishlar: {data['directions']}\n"
        f"✅ Tajriba: {data['has_experience']}\n"
        f"⏰ Vaqt: {data['time_availability']}\n"
        f"🌐 Tillar: {data['languages']}\n\n"
        f"💡 <b>Motivatsiya:</b>\n{mot}\n\n"
        f"📅 Yuborilgan: {now_str}"
    )
    for aid in ADMIN_IDS:
        try:
            await message.bot.send_message(chat_id=aid, text=admin_text, reply_markup=admin_kb)
        except Exception:
            pass
