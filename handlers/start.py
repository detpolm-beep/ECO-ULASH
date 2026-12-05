import re
import logging
from datetime import datetime

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, Contact, InlineKeyboardMarkup
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import (
    add_user, get_user, update_user_info, update_user_photo,
    log_event, get_user_lang, set_user_lang
)
from keyboards.main_kb import main_menu, admin_menu, phone_keyboard, cancel_button, lang_kb, subscribe_kb
from utils.config import ADMIN_IDS, TELEGRAM_CHANNEL, INSTAGRAM_URL
from utils.languages import t

router = Router()
logger = logging.getLogger(__name__)


class RegisterForm(StatesGroup):
    first_name = State()
    last_name = State()
    phone = State()
    birth_date = State()
    age = State()
    photo = State()
    region = State()      # Viloyat
    city = State()        # Shahar
    address = State()     # Manzil


class VolunteerApplication(StatesGroup):
    """Volontyorlik anketasi states"""
    full_name = State()
    birth_date = State()
    location = State()
    phone = State()
    telegram_username = State()
    workplace = State()
    directions = State()
    has_experience = State()
    experience_desc = State()
    motivation = State()
    time_availability = State()
    languages = State()


# ── YORDAMCHI FUNKSIYALAR ─────────────────────────────────────────────────────

async def check_subscription(bot: Bot, user_id: int) -> bool:
    try:
        ch = TELEGRAM_CHANNEL if TELEGRAM_CHANNEL.startswith("@") else "@" + TELEGRAM_CHANNEL
        member = await bot.get_chat_member(ch, user_id)
        return member.status not in ("left", "kicked", "banned")
    except Exception as e:
        logger.warning("check_subscription error: {}".format(e))
        return False  # Xato bo'lsa — obuna emas deb hisoblash, sahifa chiqsin


def get_subscribe_kb(lang: str) -> InlineKeyboardMarkup:
    return subscribe_kb(lang, TELEGRAM_CHANNEL, INSTAGRAM_URL)


# ── /start ────────────────────────────────────────────────────────────────────

@router.message(Command("reset"))
async def reset_handler(message: Message, state: FSMContext):
    """Foydalanuvchini qaytadan ro'yxatdan o'tkazish uchun ma'lumotlarni o'chirish"""
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    # Database dan foydalanuvchini o'chirish
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM users WHERE user_id = ?", (message.from_user.id,))
        await db.commit()
    
    await state.clear()
    await message.answer(
        "🔄 Akkauntingiz o'chirildi!\n\n"
        "Qaytadan ro'yxatdan o'tish uchun /start bosing.",
        reply_markup=None
    )


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    user = message.from_user
    await add_user(user.id, user.username or "", user.full_name or "")
    await log_event("start", user.id)

    lang = await get_user_lang(user.id)
    if not lang:
        await message.answer(t("uz", "choose_lang"), reply_markup=lang_kb())
        return

    db_user = await get_user(user.id)
    phone = db_user["phone"] if db_user else None

    # Ro'yxatdan o'tmaganmi?
    if not phone:
        await state.set_state(RegisterForm.first_name)
        await message.answer(t(lang, "welcome"), reply_markup=cancel_button(lang))
        return

    photo_id = db_user["photo_id"] if db_user else None
    if not photo_id:
        # Obuna tekshirish
        is_subscribed = await check_subscription(bot, user.id)
        if not is_subscribed:
            await message.answer(t(lang, "must_subscribe"), reply_markup=get_subscribe_kb(lang))
            return
        await state.set_state(RegisterForm.photo)
        await message.answer(t(lang, "enter_photo"), reply_markup=cancel_button(lang))
        return

    # Obuna tekshirish
    is_subscribed = await check_subscription(bot, user.id)
    if not is_subscribed:
        await message.answer(t(lang, "must_subscribe"), reply_markup=get_subscribe_kb(lang))
        return

    await show_main_menu(message, lang)


# ── TIL TANLASH ───────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("lang:"))
async def set_language(call: CallbackQuery, state: FSMContext, bot: Bot):
    lang = call.data.split(":")[1]
    await set_user_lang(call.from_user.id, lang)
    await call.message.edit_reply_markup(reply_markup=None)

    db_user = await get_user(call.from_user.id)
    phone = db_user["phone"] if db_user else None

    if not phone:
        await state.set_state(RegisterForm.first_name)
        await call.message.answer(t(lang, "welcome"), reply_markup=cancel_button(lang))
        await call.answer()
        return

    photo_id = db_user["photo_id"] if db_user else None
    if not photo_id:
        is_subscribed = await check_subscription(bot, call.from_user.id)
        if not is_subscribed:
            await call.message.answer(t(lang, "must_subscribe"), reply_markup=get_subscribe_kb(lang))
            await call.answer()
            return
        await state.set_state(RegisterForm.photo)
        await call.message.answer(t(lang, "enter_photo"), reply_markup=cancel_button(lang))
        await call.answer()
        return

    is_subscribed = await check_subscription(bot, call.from_user.id)
    if not is_subscribed:
        await call.message.answer(t(lang, "must_subscribe"), reply_markup=get_subscribe_kb(lang))
        await call.answer()
        return

    await show_main_menu(call.message, lang, name=call.from_user.full_name)
    await call.answer()


# ── OBUNA TEKSHIRISH ──────────────────────────────────────────────────────────

@router.callback_query(F.data == "check_sub")
async def check_subscription_callback(call: CallbackQuery, state: FSMContext, bot: Bot):
    lang = await get_user_lang(call.from_user.id) or "uz"

    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer(t(lang, "subscribed_ok"), show_alert=True)

    db_user = await get_user(call.from_user.id)
    photo_id = db_user["photo_id"] if db_user else None

    if not photo_id:
        await state.set_state(RegisterForm.photo)
        await call.message.answer(t(lang, "enter_photo"), reply_markup=cancel_button(lang))
        return

    await show_main_menu(call.message, lang, name=call.from_user.full_name)


# ── RO'YXATDAN O'TISH ────────────────────────────────────────────────────────

@router.message(RegisterForm.first_name)
async def register_first_name(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    await state.update_data(first_name=message.text.strip())
    await state.set_state(RegisterForm.last_name)
    await message.answer(
        "✅ {}\n\n{}".format(message.text.strip(), t(lang, "enter_lastname")),
        reply_markup=cancel_button(lang)
    )


@router.message(RegisterForm.last_name)
async def register_last_name(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await state.set_state(RegisterForm.first_name)
        await message.answer(t(lang, "enter_firstname"), reply_markup=cancel_button(lang))
        return
    await state.update_data(last_name=message.text.strip())
    await state.set_state(RegisterForm.phone)
    await message.answer(t(lang, "enter_phone"), reply_markup=phone_keyboard(lang))


@router.message(RegisterForm.phone, F.contact)
async def register_phone(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone=phone)
    await state.set_state(RegisterForm.birth_date)
    await message.answer(t(lang, "enter_birthdate"), reply_markup=cancel_button(lang))


@router.message(RegisterForm.phone)
async def register_phone_text(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    await message.answer(t(lang, "enter_phone"), reply_markup=phone_keyboard(lang))


@router.message(RegisterForm.birth_date)
async def register_birth_date(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    text = message.text.strip()
    if not re.match(r"^\d{2}\.\d{2}\.\d{4}$", text):
        await message.answer(t(lang, "invalid_birthdate"), reply_markup=cancel_button(lang))
        return
    try:
        datetime.strptime(text, "%d.%m.%Y")
    except ValueError:
        await message.answer(t(lang, "invalid_birthdate"), reply_markup=cancel_button(lang))
        return
    await state.update_data(birth_date=text)
    await state.set_state(RegisterForm.age)
    await message.answer(t(lang, "enter_age"), reply_markup=cancel_button(lang))


@router.message(RegisterForm.age)
async def register_age(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    text = message.text.strip()
    if not text.isdigit() or not (1 <= int(text) <= 120):
        await message.answer(t(lang, "invalid_age"), reply_markup=cancel_button(lang))
        return
    age = int(text)
    await state.update_data(age=age)
    await state.set_state(RegisterForm.photo)
    await message.answer(t(lang, "enter_photo"), reply_markup=cancel_button(lang))


@router.message(RegisterForm.photo, F.photo)
async def register_photo(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    photo_id = message.photo[-1].file_id
    await state.update_data(photo_id=photo_id)
    await update_user_photo(message.from_user.id, photo_id)
    
    # Viloyat so'rash
    await state.set_state(RegisterForm.region)
    await message.answer("🏛 Viloyatingizni kiriting:", reply_markup=cancel_button(lang))


@router.message(RegisterForm.region)
async def register_region(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    
    region = message.text.strip()
    await state.update_data(region=region)
    
    # Shahar so'rash
    await state.set_state(RegisterForm.city)
    await message.answer("🏙 Shaharingizni kiriting:", reply_markup=cancel_button(lang))


@router.message(RegisterForm.city)
async def register_city(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    
    city = message.text.strip()
    await state.update_data(city=city)
    
    # Manzil so'rash
    await state.set_state(RegisterForm.address)
    await message.answer("📍 To'liq manzilingizni kiriting:", reply_markup=cancel_button(lang))


@router.message(RegisterForm.address)
async def register_address(message: Message, state: FSMContext, bot: Bot):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    
    address = message.text.strip()
    data = await state.get_data()
    
    # Ma'lumotlarni database ga saqlash
    await update_user_info(
        message.from_user.id,
        data.get("first_name", ""),
        data.get("last_name", ""),
        data.get("phone", ""),
        data.get("birth_date", ""),
        data.get("age"),
        data.get("region", ""),
        data.get("city", ""),
        address
    )
    await log_event("registered", message.from_user.id)
    await state.clear()

    await message.answer(
        t(lang, "registered_success",
          first_name=data.get("first_name", ""),
          last_name=data.get("last_name", ""),
          phone=data.get("phone", ""),
          birth_date=data.get("birth_date", ""),
          age=data.get("age", "")) + 
        f"\n🏛 Viloyat: {data.get('region', '')}" +
        f"\n🏙 Shahar: {data.get('city', '')}" +
        f"\n📍 Manzil: {address}"
    )

    # Obuna tekshirish
    is_subscribed = await check_subscription(bot, message.from_user.id)
    if not is_subscribed:
        await message.answer(t(lang, "must_subscribe"), reply_markup=get_subscribe_kb(lang))
        return

    # QR card yuborish
    await send_id_card(message, lang, bot=bot)

    await show_main_menu(message, lang)


@router.message(RegisterForm.photo)
async def register_photo_wrong(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    if message.text == t(lang, "btn_cancel"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=cancel_button(lang))
        return
    await message.answer(t(lang, "photo_required"), reply_markup=cancel_button(lang))


from utils.qr_generator import generate_qr_card

# ── QR CARD ───────────────────────────────────────────────────────────────────

async def send_id_card(message: Message, lang: str, bot: Bot = None):
    db_user = await get_user(message.from_user.id)
    if not db_user:
        return
    full_name  = db_user["full_name"] or message.from_user.full_name
    phone      = db_user["phone"] or "-"
    birth_date = db_user["birth_date"] or "-"
    age        = db_user["age"] or "-"
    joined     = str(db_user["joined_at"])[:10] if db_user["joined_at"] else "-"
    user_id    = message.from_user.id
    photo_id   = db_user["photo_id"] or ""

    # workplace va location database da bo'lsa olish
    workplace = ""
    location  = ""
    try:
        workplace = db_user["workplace"] or ""
    except Exception:
        pass
    try:
        location = db_user["address"] or db_user["city"] or ""
    except Exception:
        pass

    # Bot token
    from utils.config import BOT_TOKEN
    bot_token = BOT_TOKEN

    try:
        verify_url = f"https://ecoulashuz.netlify.app/?id={user_id}"
        card_buf = generate_qr_card(
            user_id, full_name, phone, birth_date, age, joined,
            photo_id=photo_id,
            workplace=workplace,
            location=location,
            bot_token=bot_token
        )
        caption = t(lang, "id_card_caption",
                    full_name=full_name, phone=phone,
                    birth_date=birth_date, age=age,
                    joined=joined, user_id=user_id)
        from aiogram.types import BufferedInputFile, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        # Vertikal qator - har biri alohida qatorda
        builder.row(InlineKeyboardButton(text="🌐 Saytga o'tish", url="https://ecoulashuz.netlify.app"))
        builder.row(InlineKeyboardButton(text="✅ Guvohnoma", url=verify_url))
        await message.answer_photo(
            photo=BufferedInputFile(card_buf.read(), filename="ecoulash_id.png"),
            caption=caption,
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.warning("QR card error: {}".format(e))


# ── ASOSIY MENYU ─────────────────────────────────────────────────────────────

async def show_main_menu(message: Message, lang: str, name: str = None):
    user_name = name or message.from_user.full_name
    is_adm = message.from_user.id in ADMIN_IDS
    await message.answer(
        t(lang, "welcome_back", name=user_name),
        reply_markup=main_menu(lang, is_admin=is_adm)
    )


# ── ADMIN PANEL TUGMASI ───────────────────────────────────────────────────────

@router.message(F.text == "⚙️ Admin panel")
async def open_admin_panel(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    lang = await get_user_lang(message.from_user.id) or "uz"
    await message.answer(
        "⚙️ <b>Admin panel</b>\n\nQuyidagi bo'limlardan birini tanlang:",
        reply_markup=admin_menu(lang)
    )


# ── TIL O'ZGARTIRISH ─────────────────────────────────────────────────────────

@router.message(F.text.in_(["🌐 Tilni o'zgartirish", "🌐 Изменить язык", "🌐 Change language"]))
async def change_language(message: Message):
    await message.answer(t("uz", "choose_lang"), reply_markup=lang_kb())


# ── ASOSIY MENYU TUGMASI ──────────────────────────────────────────────────────

@router.message(F.text.in_(["🏠 Asosiy menyu", "🏠 Главное меню", "🏠 Main menu"]))
async def back_to_main(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await show_main_menu(message, lang)


# ── PROFIL ────────────────────────────────────────────────────────────────────

@router.message(F.text.in_(["👤 Mening profilim", "👤 Мой профиль", "👤 My profile"]))
async def profile_handler(message: Message, bot: Bot):
    lang = await get_user_lang(message.from_user.id) or "uz"
    db_user = await get_user(message.from_user.id)

    if not db_user:
        await message.answer(t(lang, "profile_no_photo"), reply_markup=main_menu(lang))
        return

    full_name = db_user["full_name"] or message.from_user.full_name
    phone = db_user["phone"] or "-"
    birth_date = db_user["birth_date"] or "-"
    age = db_user["age"] or "-"
    joined = str(db_user["joined_at"])[:10] if db_user["joined_at"] else "-"
    photo_id = db_user["photo_id"]
    user_id = message.from_user.id

    text = t(lang, "profile",
             full_name=full_name, phone=phone,
             birth_date=birth_date, age=age, joined=joined)

    # Profil rasmi
    if photo_id:
        await message.answer_photo(photo=photo_id, caption=text, reply_markup=main_menu(lang))
    else:
        await message.answer(text, reply_markup=main_menu(lang))

    # QR card
    try:
        from utils.config import BOT_TOKEN
        verify_url = f"https://ecoulashuz.netlify.app/?id={user_id}"

        # workplace va location
        workplace = ""
        location  = ""
        try:
            workplace = db_user["workplace"] or ""
        except Exception:
            pass
        try:
            location = db_user["address"] or db_user["city"] or ""
        except Exception:
            pass

        card_buf = generate_qr_card(
            user_id, full_name, phone, birth_date, age, joined,
            photo_id   = photo_id or "",
            workplace  = workplace,
            location   = location,
            bot_token  = BOT_TOKEN
        )
        caption = t(lang, "id_card_caption",
                    full_name=full_name, phone=phone,
                    birth_date=birth_date, age=age,
                    joined=joined, user_id=user_id)
        from aiogram.types import BufferedInputFile, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        # Vertikal qator - har biri alohida qatorda
        builder.row(InlineKeyboardButton(text="🌐 Saytga o'tish", url="https://ecoulashuz.netlify.app"))
        builder.row(InlineKeyboardButton(text="✅ Guvohnoma", url=verify_url))
        await message.answer_photo(
            photo=BufferedInputFile(card_buf.read(), filename="ecoulash_id.png"),
            caption=caption,
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.warning("Profile QR card error: {}".format(e))


# ── SAYT ─────────────────────────────────────────────────────────────────────

@router.message(F.text.in_(["🌍 ecoulash.uz saytiga o'tish", "🌍 Перейти на ecoulash.uz", "🌍 Visit ecoulash.uz"]))
async def website_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🌍 ecoulash.uz", url="https://ecoulash.uz"))
    await message.answer(
        "🌍 <b>EcoUlash rasmiy sayti</b>\n\nQuyidagi tugmani bosing:",
        reply_markup=builder.as_markup()
    )


# ── HAQIDA ────────────────────────────────────────────────────────────────────

@router.message(F.text.in_(["ℹ️ Loyiha haqida", "ℹ️ О проекте", "ℹ️ About project"]))
async def about_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await message.answer(t(lang, "about"), reply_markup=main_menu(lang))


# ── ALOQA ─────────────────────────────────────────────────────────────────────

@router.message(F.text.in_(["📞 Aloqa", "📞 Контакты", "📞 Contact"]))
async def contact_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await message.answer(t(lang, "contact"), reply_markup=main_menu(lang))


# ── YORDAM ────────────────────────────────────────────────────────────────────

@router.message(Command("help"))
async def help_handler(message: Message):
    lang = await get_user_lang(message.from_user.id) or "uz"
    await message.answer(
        "🆘 <b>Yordam / Help</b>\n\n/start — Botni qayta ishga tushirish\n/help — Yordam",
        reply_markup=main_menu(lang)
    )
