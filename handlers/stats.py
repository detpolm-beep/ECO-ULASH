import io
import os
import qrcode
from PIL import Image, ImageDraw, ImageFont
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


def _load_font(size: int):
    font_path = os.path.join("fonts", "Roboto-Black.ttf")
    if os.path.exists(font_path):
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def build_qr_card(user_id: int, full_name: str, eco_points: int) -> bytes:
    w, h = 800, 440
    card = Image.new("RGB", (w, h), color=(16, 46, 34))
    draw = ImageDraw.Draw(card)

    # Top accent bar
    draw.rectangle([(0, 0), (w, 86)], fill=(26, 94, 62))
    # Outer subtle border
    draw.rounded_rectangle([(12, 12), (w - 12, h - 12)], radius=22, outline=(74, 222, 128), width=3)

    f_title = _load_font(34)
    f_sub = _load_font(20)
    f_label = _load_font(22)
    f_val = _load_font(28)

    draw.text((38, 24), "ECO-ULASH  |  ID KARTA", fill=(255, 255, 255), font=f_title)

    # White QR frame on the right
    qr_box_x, qr_box_y, qr_box_s = 530, 115, 220
    draw.rounded_rectangle(
        [(qr_box_x - 10, qr_box_y - 10), (qr_box_x + qr_box_s + 10, qr_box_y + qr_box_s + 10)],
        radius=16,
        fill=(255, 255, 255),
    )
    qr = qrcode.QRCode(box_size=6, border=1)
    qr.add_data(f"https://eco-ulash-production.up.railway.app/?uid={user_id}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#0f2e22", back_color="white").convert("RGB").resize((qr_box_s, qr_box_s))
    card.paste(qr_img, (qr_box_x, qr_box_y))

    rank = get_eco_rank(eco_points)
    draw.text((40, 120), "FOYDALANUVCHI:", fill=(134, 239, 172), font=f_label)
    draw.text((40, 150), full_name[:22], fill=(255, 255, 255), font=f_val)

    draw.text((40, 210), "ID RAQAM:", fill=(134, 239, 172), font=f_label)
    draw.text((40, 240), str(user_id), fill=(255, 255, 255), font=f_val)

    draw.text((40, 300), "ECO-BALLAR & DARAJA:", fill=(134, 239, 172), font=f_label)
    draw.text((40, 330), f"{eco_points} ball  |  {rank}", fill=(250, 204, 21), font=f_val)

    draw.text((530, 360), "Bir buyum - ikki karra foyda!", fill=(187, 247, 208), font=f_sub)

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
