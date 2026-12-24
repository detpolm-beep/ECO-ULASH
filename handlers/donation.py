from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import pg
from handlers.start import main_menu_kb
from handlers.admin import notify_admins

router = Router()


class DonationState(StatesGroup):
    item_name = State()
    quantity = State()
    photo = State()
    description = State()


def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )


def skip_photo_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⏭ Rasmsiz davom etish")],
            [KeyboardButton(text="❌ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


@router.message(F.text == "🎁 Ehson qilish")
async def don_start(message: Message, state: FSMContext):
    await state.set_state(DonationState.item_name)
    await message.answer(
        "🎁 <b>Ehson qilish</b>\n\nNima ehson qilmoqchisiz? Buyum nomini yozing:",
        reply_markup=cancel_kb(),
    )


@router.message(DonationState.item_name, F.text == "❌ Bekor qilish")
@router.message(DonationState.quantity, F.text == "❌ Bekor qilish")
@router.message(DonationState.photo, F.text == "❌ Bekor qilish")
@router.message(DonationState.description, F.text == "❌ Bekor qilish")
@router.message(Command("cancel"))
async def don_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("❌ Ehson bekor qilindi.", reply_markup=main_menu_kb(message.from_user.id))


@router.message(DonationState.item_name)
async def don_item_name(message: Message, state: FSMContext):
    await state.update_data(item_name=message.text.strip())
    await state.set_state(DonationState.quantity)
    await message.answer("🔢 Nechta? (sonini kiriting, masalan: 1):")


@router.message(DonationState.quantity)
async def don_quantity(message: Message, state: FSMContext):
    txt = message.text.strip()
    if not txt.isdigit() or int(txt) <= 0:
        await message.answer("❗ Iltimos, musbat son kiriting (masalan: 1):")
        return
    await state.update_data(quantity=int(txt))
    await state.set_state(DonationState.photo)
    await message.answer(
        "📸 Buyumning rasmini yuboring (yoki 'Rasmsiz davom etish' tugmasini bosing):",
        reply_markup=skip_photo_kb(),
    )


@router.message(DonationState.photo, F.photo)
async def don_photo(message: Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(photo_id=photo_id)
    await state.set_state(DonationState.description)
    await message.answer("📝 Qisqacha tavsif yozing (holati, o'lchami va h.k.):", reply_markup=cancel_kb())


@router.message(DonationState.photo, F.text == "⏭ Rasmsiz davom etish")
async def don_skip_photo(message: Message, state: FSMContext):
    await state.update_data(photo_id=None)
    await state.set_state(DonationState.description)
    await message.answer("📝 Qisqacha tavsif yozing (holati, o'lchami va h.k.):", reply_markup=cancel_kb())


@router.message(DonationState.description)
async def don_description(message: Message, state: FSMContext):
    data = await state.get_data()
    desc = message.text.strip()
    uid = message.from_user.id

    async with pg.connect() as db:
        await db.execute(
            "INSERT INTO donations (donor_id, item_name, quantity, description, photo_id) VALUES (?,?,?,?,?)",
            (uid, data["item_name"], data["quantity"], desc, data.get("photo_id")),
        )
        async with db.execute("SELECT id FROM donations WHERE donor_id=? ORDER BY id DESC LIMIT 1", (uid,)) as cur:
            row = await cur.fetchone()
        await db.commit()

    don_id = row["id"] if row else 0
    await state.clear()
    await message.answer(
        "✅ <b>Ehsoningiz qabul qilindi!</b>\nAdmin tasdiqlaganidan so'ng sizga <b>+15 🌱 Eco-ball</b> beriladi.",
        reply_markup=main_menu_kb(uid),
    )

    admin_text = (
        f"🔔 <b>Yangi ehson (#{don_id})</b>\n"
        f"👤 {message.from_user.full_name} (<code>{uid}</code>)\n"
        f"📦 <b>{data['item_name']}</b> ({data['quantity']} dona)\n"
        f"📝 {desc}"
    )
    await notify_admins(message.bot, admin_text, "donation", don_id, data.get("photo_id"))
