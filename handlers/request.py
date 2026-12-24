from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import pg
from handlers.start import main_menu_kb
from handlers.admin import notify_admins

router = Router()


class RequestState(StatesGroup):
    item_name = State()
    quantity = State()
    phone = State()
    address = State()
    description = State()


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


@router.message(F.text == "📋 So'rov yuborish")
async def req_start(message: Message, state: FSMContext):
    await state.set_state(RequestState.item_name)
    await message.answer(
        "📋 <b>So'rov yuborish</b>\n\nQaysi buyum kerak? Nomini yozing:",
        reply_markup=cancel_kb(),
    )


@router.message(RequestState.item_name, F.text == "❌ Bekor qilish")
@router.message(RequestState.quantity, F.text == "❌ Bekor qilish")
@router.message(RequestState.phone, F.text == "❌ Bekor qilish")
@router.message(RequestState.address, F.text == "❌ Bekor qilish")
@router.message(RequestState.description, F.text == "❌ Bekor qilish")
@router.message(Command("cancel"))
async def req_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("❌ So'rov bekor qilindi.", reply_markup=main_menu_kb(message.from_user.id))


@router.message(RequestState.item_name)
async def req_item_name(message: Message, state: FSMContext):
    await state.update_data(item_name=message.text.strip())
    await state.set_state(RequestState.quantity)
    await message.answer("🔢 Nechta kerak? (sonini kiriting, masalan: 1):")


@router.message(RequestState.quantity)
async def req_quantity(message: Message, state: FSMContext):
    txt = message.text.strip()
    if not txt.isdigit() or int(txt) <= 0:
        await message.answer("❗ Iltimos, musbat son kiriting (masalan: 1):")
        return
    await state.update_data(quantity=int(txt))
    await state.set_state(RequestState.phone)
    await message.answer(
        "📞 Telefon raqamingizni kiriting yoki tugma orqali yuboring:",
        reply_markup=phone_kb(),
    )


@router.message(RequestState.phone)
async def req_phone(message: Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text.strip()
    await state.update_data(phone=phone)
    await state.set_state(RequestState.address)
    await message.answer("📍 Manzilingizni kiriting (shahar/tuman, ko'cha):", reply_markup=cancel_kb())


@router.message(RequestState.address)
async def req_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await state.set_state(RequestState.description)
    await message.answer("📝 Qo'shimcha izoh yozing (yoki '-' deb yuboring):")


@router.message(RequestState.description)
async def req_description(message: Message, state: FSMContext):
    data = await state.get_data()
    note = message.text.strip()
    full_desc = f"📞 Tel: {data['phone']}\n📍 Manzil: {data['address']}"
    if note and note != "-":
        full_desc += f"\n📝 Izoh: {note}"

    uid = message.from_user.id
    async with pg.connect() as db:
        await db.execute(
            "INSERT INTO requests (user_id, item_name, quantity, description) VALUES (?,?,?,?)",
            (uid, data["item_name"], data["quantity"], full_desc),
        )
        async with db.execute("SELECT id FROM requests WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,)) as cur:
            row = await cur.fetchone()
        await db.execute(
            "UPDATE users SET phone = COALESCE(NULLIF(?, ''), phone), address = ? WHERE user_id = ?",
            (data["phone"], data["address"], uid),
        )
        await db.commit()

    req_id = row["id"] if row else 0
    await state.clear()
    await message.answer(
        "✅ <b>So'rovingiz qabul qilindi!</b>\n\n"
        f"📦 Buyum: <b>{data['item_name']}</b> ({data['quantity']} dona)\n"
        f"📞 Tel: {data['phone']}\n"
        f"📍 Manzil: {data['address']}",
        reply_markup=main_menu_kb(uid),
    )

    admin_text = (
        f"🔔 <b>Yangi so'rov (#{req_id})</b>\n"
        f"👤 {message.from_user.full_name} (<code>{uid}</code>)\n"
        f"📦 <b>{data['item_name']}</b> ({data['quantity']} dona)\n"
        f"{full_desc}"
    )
    await notify_admins(message.bot, admin_text, "request", req_id)
