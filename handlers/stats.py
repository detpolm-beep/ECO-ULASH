import io
import qrcode
from PIL import Image, ImageDraw
from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile

from database import pg

router = Router()


def get_eco_rank(points: int) -> str:
    if points >= 150:
        return "🌳 Eco-qahramon"
    if points >= 50:
        return "🌿 Eco-faol"
    return "🌱 Yashil boshlovchi"


def build_qr_card(user_id: int, full_name: str, eco_points: int) -> bytes:
    card = Image.new("RGB", (600, 320), color=(20, 45, 35))
    draw = ImageDraw.Draw(card)

    qr = qrcode.QRCode(box_size=6, border=2)
    qr.add_data(f"https://eco-ulash-production.up.railway.app/?uid={user_id}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    qr_img = qr_img.resize((200, 200))
    card.paste(qr_img, (370, 60))

    draw.text((30, 40), "ECO-ULASH ID CARD", fill=(120, 230, 150))
    draw.text((30, 100), f"Ism: {full_name[:26]}", fill=(255, 255, 255))
    draw.text((30, 145), f"ID: {user_id}", fill=(200, 220, 210))
    draw.text((30, 190), f"Eco-ballar: {eco_points}", fill=(160, 245, 170))
    draw.text((30, 255), "eco-ulash.uz", fill=(130, 160, 145))

    buf = io.BytesIO()
    card.save(buf, format="PNG")
    return buf.getvalue()


@router.message(F.text == "📊 Mening statistikam")
async def my_stats(message: Message):
    uid = message.from_user.id
    async with pg.connect() as db:
        async with db.execute("SELECT full_name, eco_points FROM users WHERE user_id = ?", (uid,)) as cur:
            u = await cur.fetchone()
        async with db.execute("SELECT COUNT(*) AS c FROM donations WHERE donor_id = ?", (uid,)) as cur:
            d_cnt = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM requests WHERE user_id = ?", (uid,)) as cur:
            r_cnt = (await cur.fetchone())["c"]

    name = (u["full_name"] if u and u["full_name"] else message.from_user.full_name) or "Foydalanuvchi"
    pts = (u["eco_points"] if u and u["eco_points"] is not None else 0)
    rank = get_eco_rank(pts)

    caption = (
        f"📊 <b>Sizning statistikangiz</b>\n\n"
        f"👤 Ism: <b>{name}</b>\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"🏅 Daraja: <b>{rank}</b>\n"
        f"🌱 Eco-ballar: <b>{pts}</b>\n"
        f"🎁 Ehsonlar: <b>{d_cnt}</b>\n"
        f"📋 So'rovlar: <b>{r_cnt}</b>"
    )
    png_bytes = build_qr_card(uid, name, pts)
    await message.answer_photo(
        photo=BufferedInputFile(png_bytes, filename=f"ecoulash_{uid}.png"),
        caption=caption,
    )
