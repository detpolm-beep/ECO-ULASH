"""
Volontyorlik anketasi handler
"""
import logging
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
import aiosqlite
import os

from database.db import get_user_lang
from keyboards.main_kb import main_menu, cancel_button

router = Router()
logger = logging.getLogger(__name__)

DB_PATH = "/tmp/ecoulash.db" if os.path.exists("/tmp") else "ecoulash.db"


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


# ── ANKETA BOSHI ──────────────────────────────────────────────────────────────

@router.message(F.text.in_(["📋 Volontyorlik anketasi", "📋 Анкета волонтера", "📋 Volunteer Application"]))
async def start_application(message: Message, state: FSMContext):
    """Anketa boshlash"""
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    welcome_text = """
🌿 <b>«Eco Ulash» Volontyorlar Qabuli Anketasi</b>

Assalomu alaykum! «Eco Ulash» (ecoulash.uz) ijtimoiy-ekologik loyihasi jamoasiga qo'shilish istagida ekanligingizdan xursandmiz! 

📋 <b>Saralash bosqichidan o'tish uchun quyidagi savollarga aniq va samimiy javob bering.</b>

✅ Saralangan nomzodlar bilan tez orada bog'lanamiz!

━━━━━━━━━━━━━━━━━━━━━━━

<b>1-bo'lim: Shaxsiy ma'lumotlar</b>

👤 <b>Ism va familiyangiz:</b>
    """
    
    await state.set_state(VolunteerApplication.full_name)
    await message.answer(welcome_text, reply_markup=cancel_button(lang))


# ── 1. ISM VA FAMILIYA ───────────────────────────────────────────────────────

@router.message(VolunteerApplication.full_name)
async def app_full_name(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    full_name = message.text.strip()
    await state.update_data(full_name=full_name)
    await state.set_state(VolunteerApplication.birth_date)
    
    await message.answer(
        "🎂 <b>Tug'ilgan sanangiz (kun.oy.yil):</b>\n\n"
        "Masalan: <code>15.03.2000</code>",
        reply_markup=cancel_button(lang)
    )


# ── 2. TUG'ILGAN SANA ────────────────────────────────────────────────────────

@router.message(VolunteerApplication.birth_date)
async def app_birth_date(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    birth_date = message.text.strip()
    await state.update_data(birth_date=birth_date)
    await state.set_state(VolunteerApplication.location)
    
    await message.answer(
        "🏛 <b>Yashash hududingiz (Viloyat / Shahar / Tuman):</b>\n\n"
        "Masalan: <code>Toshkent shahar, Yunusobod tumani</code>",
        reply_markup=cancel_button(lang)
    )


# ── 3. HUDUD ─────────────────────────────────────────────────────────────────

@router.message(VolunteerApplication.location)
async def app_location(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    location = message.text.strip()
    await state.update_data(location=location)
    await state.set_state(VolunteerApplication.phone)
    
    await message.answer(
        "📱 <b>Telefon raqamingiz:</b>\n\n"
        "Masalan: <code>+998901234567</code>",
        reply_markup=cancel_button(lang)
    )


# ── 4. TELEFON ───────────────────────────────────────────────────────────────

@router.message(VolunteerApplication.phone)
async def app_phone(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    phone = message.text.strip()
    await state.update_data(phone=phone)
    await state.set_state(VolunteerApplication.telegram_username)
    
    await message.answer(
        "💬 <b>Telegram username (@username):</b>\n\n"
        "Masalan: <code>@john_doe</code>",
        reply_markup=cancel_button(lang)
    )


# ── 5. TELEGRAM USERNAME ─────────────────────────────────────────────────────

@router.message(VolunteerApplication.telegram_username)
async def app_telegram(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    telegram_username = message.text.strip()
    await state.update_data(telegram_username=telegram_username)
    await state.set_state(VolunteerApplication.workplace)
    
    await message.answer(
        "🏫 <b>O'qish yoki ish joyingiz:</b>\n\n"
        "Maktab, litsey, universitet yoki ish joyi nomini kiriting.\n\n"
        "Masalan: <code>TATU, Kompyuter fanlari fakulteti</code>",
        reply_markup=cancel_button(lang)
    )


# ── 6. ISH/O'QUV JOY ─────────────────────────────────────────────────────────

@router.message(VolunteerApplication.workplace)
async def app_workplace(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    workplace = message.text.strip()
    await state.update_data(workplace=workplace)
    await state.set_state(VolunteerApplication.directions)
    
    # Yo'nalishlar tugmalari
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Tayyor", callback_data="directions_done")
    builder.button(text="📋 Tashkiliy ishlar", callback_data="dir_organization")
    builder.button(text="📱 Media va SMM", callback_data="dir_media")
    builder.button(text="📦 Saralash va logistika", callback_data="dir_logistics")
    builder.button(text="🤝 Hamkorlar bilan ishlash", callback_data="dir_partners")
    builder.button(text="📚 Ta'lim va treninglar", callback_data="dir_education")
    builder.adjust(1, 2, 2, 1)
    
    await message.answer(
        "<b>2-bo'lim: Yo'nalish va tajriba</b>\n\n"
        "🎯 <b>Qaysi yo'nalishda yordam bera olasiz?</b>\n"
        "(Bir nechta variantni tanlashingiz mumkin)\n\n"
        "📋 <b>Tashkiliy ishlar</b> — Tadbirlar, aksiyalar tashkillashtirish\n"
        "📱 <b>Media va SMM</b> — Rasm/video, montaj, kontent, dizayn\n"
        "📦 <b>Saralash va logistika</b> — Buyumlar saralash, yetkazish\n"
        "🤝 <b>Hamkorlar</b> — Maktablar, tashkilotlar bilan aloqa\n"
        "📚 <b>Ta'lim</b> — Darslar o'tishda yordam\n\n"
        "👇 Tugmalarni bosing, keyin ✅ Tayyor bosing:",
        reply_markup=builder.as_markup()
    )


# ── Yo'nalishlar tanlash ─────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("dir_"))
async def select_direction(callback: Message, state: FSMContext):
    """Yo'nalish tanlash"""
    data = await state.get_data()
    selected = data.get("selected_directions", [])
    
    direction_map = {
        "dir_organization": "Tashkiliy ishlar",
        "dir_media": "Media va SMM",
        "dir_logistics": "Saralash va logistika",
        "dir_partners": "Hamkorlar bilan ishlash",
        "dir_education": "Ta'lim va treninglar"
    }
    
    dir_name = direction_map.get(callback.data)
    
    if dir_name in selected:
        selected.remove(dir_name)
        await callback.answer(f"❌ {dir_name} olib tashlandi")
    else:
        selected.append(dir_name)
        await callback.answer(f"✅ {dir_name} tanlandi")
    
    await state.update_data(selected_directions=selected)


@router.callback_query(F.data == "directions_done")
async def directions_done(callback: Message, state: FSMContext):
    """Yo'nalishlar tanlash tugadi"""
    data = await state.get_data()
    selected = data.get("selected_directions", [])
    
    if not selected:
        await callback.answer("⚠️ Kamida bitta yo'nalish tanlang!", show_alert=True)
        return
    
    directions_text = ", ".join(selected)
    await state.update_data(directions=directions_text)
    await state.set_state(VolunteerApplication.has_experience)
    
    # Tajriba tugmalari
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Ha, tajribam bor", callback_data="exp_yes")
    builder.button(text="❌ Yo'q, birinchi tajribam", callback_data="exp_no")
    builder.adjust(1)
    
    await callback.message.edit_text(
        f"✅ Tanlangan yo'nalishlar: <b>{directions_text}</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🎓 <b>Avval volontyorlik yoki ijtimoiy loyihalarda qatnashganmisiz?</b>",
        reply_markup=builder.as_markup()
    )


# ── 7. TAJRIBA BORLIGI ───────────────────────────────────────────────────────

@router.callback_query(F.data.in_(["exp_yes", "exp_no"]))
async def app_has_experience(callback: Message, state: FSMContext):
    lang = await get_user_lang(callback.from_user.id) or "uz"
    
    has_exp = "Ha, tajribam bor" if callback.data == "exp_yes" else "Yo'q, bu birinchi tajribam"
    await state.update_data(has_experience=has_exp)
    
    if callback.data == "exp_yes":
        await state.set_state(VolunteerApplication.experience_desc)
        await callback.message.edit_text(
            "📝 <b>Qaysi loyihalarda qatnashgansiz va nima ish qilgansiz?</b>\n\n"
            "To'liq yozib bering:"
        )
    else:
        await state.update_data(experience_desc="Tajriba yo'q")
        await state.set_state(VolunteerApplication.motivation)
        await callback.message.edit_text(
            "💡 <b>3-bo'lim: Motivatsiya va vaqt</b>\n\n"
            "❓ <b>Nima uchun aynan «Eco Ulash» jamoasiga qo'shilmoqchisiz?</b>\n"
            "<b>Loyihaga qanday hissa qo'sha olasiz?</b>\n\n"
            "To'liq va samimiy yozing (bu eng muhim savol!):"
        )


# ── 8. TAJRIBA TAVSIFI ───────────────────────────────────────────────────────

@router.message(VolunteerApplication.experience_desc)
async def app_experience_desc(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    experience_desc = message.text.strip()
    await state.update_data(experience_desc=experience_desc)
    await state.set_state(VolunteerApplication.motivation)
    
    await message.answer(
        "💡 <b>3-bo'lim: Motivatsiya va vaqt</b>\n\n"
        "❓ <b>Nima uchun aynan «Eco Ulash» jamoasiga qo'shilmoqchisiz?</b>\n"
        "<b>Loyihaga qanday hissa qo'sha olasiz?</b>\n\n"
        "To'liq va samimiy yozing (bu eng muhim savol!):",
        reply_markup=cancel_button(lang)
    )


# ── 9. MOTIVATSIYA ───────────────────────────────────────────────────────────

@router.message(VolunteerApplication.motivation)
async def app_motivation(message: Message, state: FSMContext):
    lang = await get_user_lang(message.from_user.id) or "uz"
    
    if message.text in ["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        await message.answer("Anketa bekor qilindi.", reply_markup=main_menu(lang))
        return
    
    motivation = message.text.strip()
    await state.update_data(motivation=motivation)
    await state.set_state(VolunteerApplication.time_availability)
    
    # Vaqt tugmalari
    builder = InlineKeyboardBuilder()
    builder.button(text="2-4 soat", callback_data="time_2-4")
    builder.button(text="5-8 soat", callback_data="time_5-8")
    builder.button(text="8+ soat (faol)", callback_data="time_8+")
    builder.adjust(1)
    
    await message.answer(
        "⏰ <b>Haftasiga necha soat vaqtingizni volontyorlikka ajrata olasiz?</b>",
        reply_markup=builder.as_markup()
    )


# ── 10. VAQT ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("time_"))
async def app_time(callback: Message, state: FSMContext):
    time_map = {
        "time_2-4": "2-4 soat",
        "time_5-8": "5-8 soat",
        "time_8+": "8+ soat (juda faol)"
    }
    
    time_avail = time_map.get(callback.data, "2-4 soat")
    await state.update_data(time_availability=time_avail)
    await state.set_state(VolunteerApplication.languages)
    
    # Tillar tugmalari
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Tayyor", callback_data="lang_done")
    builder.button(text="🇺🇿 O'zbek", callback_data="lang_uz")
    builder.button(text="🇷🇺 Rus", callback_data="lang_ru")
    builder.button(text="🇬🇧 Ingliz", callback_data="lang_en")
    builder.button(text="🌍 Boshqa", callback_data="lang_other")
    builder.adjust(1, 2, 2)
    
    await callback.message.edit_text(
        f"✅ Tanlandi: <b>{time_avail}</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🌐 <b>Qaysi tillarni bilasiz?</b>\n"
        "(Bir nechtasini tanlang, keyin ✅ Tayyor bosing):",
        reply_markup=builder.as_markup()
    )


# ── Tillar tanlash ───────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("lang_"))
async def select_language(callback: Message, state: FSMContext):
    if callback.data == "lang_done":
        # Anketani tugatish
        await finish_application(callback, state)
        return
    
    data = await state.get_data()
    selected_langs = data.get("selected_languages", [])
    
    lang_map = {
        "lang_uz": "O'zbek tili",
        "lang_ru": "Rus tili",
        "lang_en": "Ingliz tili",
        "lang_other": "Boshqa"
    }
    
    lang_name = lang_map.get(callback.data)
    
    if lang_name in selected_langs:
        selected_langs.remove(lang_name)
        await callback.answer(f"❌ {lang_name} olib tashlandi")
    else:
        selected_langs.append(lang_name)
        await callback.answer(f"✅ {lang_name} tanlandi")
    
    await state.update_data(selected_languages=selected_langs)


# ── ANKETA TUGASHI ───────────────────────────────────────────────────────────

async def finish_application(callback: Message, state: FSMContext):
    """Anketani tugatish va saqlash"""
    lang = await get_user_lang(callback.from_user.id) or "uz"
    data = await state.get_data()
    
    # Tillar
    selected_langs = data.get("selected_languages", ["O'zbek tili"])
    languages = ", ".join(selected_langs) if selected_langs else "O'zbek tili"
    
    # Database ga saqlash
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO volunteer_applications (
                user_id, full_name, birth_date, location, phone, telegram_username,
                workplace, directions, has_experience, experience_desc, motivation,
                time_availability, languages, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            callback.from_user.id,
            data.get("full_name"),
            data.get("birth_date"),
            data.get("location"),
            data.get("phone"),
            data.get("telegram_username"),
            data.get("workplace"),
            data.get("directions"),
            data.get("has_experience"),
            data.get("experience_desc", ""),
            data.get("motivation"),
            data.get("time_availability"),
            languages,
            "pending"
        ))
        await db.commit()
    
    await state.clear()
    
    success_message = f"""
✅ <b>Anketa muvaffaqiyatli yuborildi!</b>

━━━━━━━━━━━━━━━━━━━━━━━

📋 <b>Sizning ma'lumotlaringiz:</b>

👤 Ism: {data.get('full_name')}
🎂 Tug'ilgan sana: {data.get('birth_date')}
🏛 Hudud: {data.get('location')}
📱 Telefon: {data.get('phone')}
💬 Telegram: {data.get('telegram_username')}
🏫 Ish/O'quv joyi: {data.get('workplace')}

🎯 Yo'nalishlar: {data.get('directions')}
⏰ Vaqt: {data.get('time_availability')}
🌐 Tillar: {languages}

━━━━━━━━━━━━━━━━━━━━━━━

🔔 <b>Saralash natijasi haqida tez orada xabar beramiz!</b>

Rahmat! 🌿
    """
    
    await callback.message.edit_text(success_message)
    await callback.message.answer(
        "🏠 Asosiy menyuga qaytdingiz:",
        reply_markup=main_menu(lang)
    )


# ── ADMIN: ANKETALARNI KO'RISH ───────────────────────────────────────────────

@router.message(F.text == "🙋 Volontyorlar bo'lmoqchilar")
async def admin_view_applications(message: Message):
    """Admin uchun anketalarni ko'rish"""
    from utils.config import ADMIN_IDS
    if message.from_user.id not in ADMIN_IDS:
        return
    
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM volunteer_applications 
            ORDER BY created_at DESC LIMIT 10
        """) as cur:
            apps = await cur.fetchall()
    
    if not apps:
        await message.answer("📋 Hozircha anketalar yo'q.")
        return
    
    for app in apps:
        status_emoji = "⏳" if app["status"] == "pending" else "✅" if app["status"] == "accepted" else "❌"
        
        text = f"""
{status_emoji} <b>Anketa #{app['id']}</b>

👤 Ism: {app['full_name']}
🎂 Tug'ilgan sana: {app['birth_date']}
🏛 Hudud: {app['location']}
📱 Telefon: {app['phone']}
💬 Telegram: {app['telegram_username']}
🏫 Ish joyi: {app['workplace']}
🎯 Yo'nalishlar: {app['directions']}
✅ Tajriba: {app['has_experience']}
⏰ Vaqt: {app['time_availability']}
🌐 Tillar: {app['languages']}

💡 <b>Motivatsiya:</b>
{app['motivation'][:300]}{'...' if len(app['motivation']) > 300 else ''}

📅 Yuborilgan: {str(app['created_at'])[:16]}
        """
        
        # Qabul/Rad etish tugmalari
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="✅ Qabul qilish",
                callback_data=f"app_accept_{app['id']}_{app['user_id']}"
            ),
            InlineKeyboardButton(
                text="❌ Rad etish",
                callback_data=f"app_reject_{app['id']}_{app['user_id']}"
            )
        )
        
        await message.answer(text, reply_markup=builder.as_markup())


# ── ADMIN: ANKETANI QABUL QILISH ─────────────────────────────────────────────

@router.callback_query(F.data.startswith("app_accept_"))
async def accept_application(callback, state: FSMContext):
    """Anketani qabul qilish va foydalanuvchiga chiroyli karta yuborish"""
    parts = callback.data.split("_")
    app_id  = int(parts[2])
    user_id = int(parts[3])

    # Status yangilash va anketa ma'lumotlarini olish
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE volunteer_applications SET status='accepted' WHERE id=?",
            (app_id,)
        )
        await db.commit()
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM volunteer_applications WHERE id=?", (app_id,)
        ) as cur:
            app = await cur.fetchone()

    # Foydalanuvchi rasmini database dan olish
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id=?", (user_id,)
        ) as cur:
            db_user = await cur.fetchone()

    await callback.answer("✅ Qabul qilindi!")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"✅ Anketa #{app_id} qabul qilindi! Foydalanuvchiga karta yuborilmoqda...")

    # Foydalanuvchiga chiroyli karta yuborish
    try:
        from utils.qr_generator import generate_qr_card
        from utils.config import BOT_TOKEN
        from aiogram.types import BufferedInputFile, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        from datetime import datetime

        # Ma'lumotlar
        full_name  = app["full_name"] if app else (db_user["full_name"] if db_user else "Foydalanuvchi")
        photo_id   = db_user["photo_id"] if db_user else ""
        joined     = datetime.now().strftime("%d.%m.%Y")
        workplace  = app["workplace"] if app else ""
        location   = app["location"] if app else ""

        # Chiroyli karta generatsiya
        card_buf = generate_qr_card(
            user_id    = user_id,
            full_name  = full_name,
            phone      = app["phone"] if app else "",
            birth_date = app["birth_date"] if app else "",
            age        = "",
            joined     = joined,
            photo_id   = photo_id,
            workplace  = workplace,
            location   = location,
            bot_token  = BOT_TOKEN
        )

        caption = (
            f"🎉 <b>Tabriklaymiz, {full_name.split()[0]}!</b>\n\n"
            f"✅ Siz <b>«Eco Ulash»</b> jamoasiga\n"
            f"<b>volontyorlik anketasidan muvaffaqiyatli o'tdingiz!</b>\n\n"
            f"🪪 Sizning volontyorlik kartangiz tayyor!\n"
            f"Uni saqlab qo'ying — bu sizning rasmiy hujjatingiz.\n\n"
            f"🌿 <b>Yashil Qadam • Eco Ulash Jamoasi</b>"
        )

        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(
            text="🌐 Saytga o'tish",
            url="https://ecoulashuz.netlify.app"
        ))

        await callback.bot.send_photo(
            chat_id    = user_id,
            photo      = BufferedInputFile(card_buf.read(), filename="eco_ulash_volunteer.png"),
            caption    = caption,
            reply_markup = builder.as_markup()
        )

        logger.info(f"Volontyorlik kartasi yuborildi: user_id={user_id}")

    except Exception as e:
        logger.warning(f"Karta yuborib bo'lmadi: {e}")
        # Oddiy xabar yuborish (karta ishlamasa)
        try:
            await callback.bot.send_message(
                user_id,
                "🎉 <b>Tabriklaymiz!</b>\n\n"
                "✅ Sizning <b>«Eco Ulash»</b> volontyorlik anketangiz "
                "<b>qabul qilindi!</b>\n\n"
                "Tez orada siz bilan bog'lanamiz. Rahmat! 🌿"
            )
        except Exception as e2:
            logger.warning(f"Oddiy xabar ham yuborib bo'lmadi: {e2}")


# ── ADMIN: ANKETANI RAD ETISH ─────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app_reject_"))
async def reject_application(callback: Message, state: FSMContext):
    """Anketani rad etish"""
    parts = callback.data.split("_")
    app_id = int(parts[2])
    user_id = int(parts[3])
    
    # Status yangilash
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE volunteer_applications SET status='rejected' WHERE id=?",
            (app_id,)
        )
        await db.commit()
    
    await callback.answer("❌ Rad etildi!")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Anketa #{app_id} rad etildi!")
    
    # Foydalanuvchiga xabar yuborish
    try:
        await callback.bot.send_message(
            user_id,
            "ℹ️ <b>Eco Ulash</b>\n\n"
            "Afsuski, bu safar anketangiz tanlanmadi.\n"
            "Kelajakda yana urinib ko'ring! 🌿"
        )
    except Exception as e:
        logger.warning(f"Foydalanuvchiga xabar yuborib bo'lmadi: {e}")
