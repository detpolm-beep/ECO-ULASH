from aiogram import Router, F
from aiogram.types import Message

from database import pg

router = Router()


@router.message(F.text == "📦 Buyumlar")
async def show_items(message: Message):
    async with pg.connect() as db:
        async with db.execute(
            "SELECT id, item_name, quantity, description, photo_id "
            "FROM donations WHERE status IN ('approved', 'pending') "
            "ORDER BY id DESC LIMIT 10"
        ) as cur:
            rows = await cur.fetchall()

    if not rows:
        await message.answer("📦 Hozircha mavjud buyumlar yo'q.")
        return

    for r in rows:
        caption = (
            f"📦 <b>{r['item_name']}</b> (#{r['id']})\n"
            f"🔢 Soni: <b>{r['quantity']}</b>\n"
            f"📝 {r['description'] or 'Tavsif yo‘q'}"
        )
        if r["photo_id"]:
            await message.answer_photo(photo=r["photo_id"], caption=caption)
        else:
            await message.answer(caption)
