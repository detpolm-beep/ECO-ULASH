import io
import os
from datetime import date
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


def _center_text(draw: ImageDraw.ImageDraw, y: int, text: str, font, fill, w: int = 720):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((w - tw) // 2, y), text, font=font, fill=fill)


def build_qr_card(
    user_id: int,
    full_name: str,
    eco_points: int,
    address: str = "",
    joined: str = "",
    user_photo_bytes: bytes | None = None,
) -> bytes:
    w, h = 720, 1000
    card = Image.new("RGB", (w, h), color=(255, 255, 255))
    draw = ImageDraw.Draw(card)

    # Blue rounded outer border
    draw.rounded_rectangle([(10, 10), (w - 10, h - 10)], radius=28, outline=(91, 142, 201), width=4)

    f_brand = _load_font(52)
    f_sub = _load_font(28)
    f_tag = _load_font(20)
    f_role = _load_font(32)
    f_id = _load_font(22)
    f_name = _load_font(30)
    f_info = _load_font(22)
    f_foot = _load_font(22)

    _center_text(draw, 48, "ECO ULASH", f_brand, (21, 99, 51), w)
    _center_text(draw, 114, "YASHIL QADAM", f_sub, (46, 155, 86), w)
    _center_text(draw, 154, "IJTIMOIY-EKOLOGIK HARAKAT", f_tag, (105, 115, 125), w)

    draw.line([(45, 195), (w - 45, 195)], fill=(220, 225, 230), width=2)

    short_name = full_name.split()[0] if full_name else "Foydalanuvchi"
    _center_text(draw, 220, f"Volunteer  |  {short_name}", f_role, (43, 93, 168), w)
    _center_text(draw, 266, f"ID {user_id}", f_id, (105, 115, 125), w)

    # Left: Blue QR code
    qr_s = 250
    qr_x, qr_y = 48, 320
    draw.rounded_rectangle([(qr_x - 10, qr_y - 10), (qr_x + qr_s + 10, qr_y + qr_s + 10)], radius=18, outline=(91, 142, 201), width=2)
    qr = qrcode.QRCode(box_size=8, border=1)
    qr.add_data(f"https://eco-ulash-production.up.railway.app/?uid={user_id}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#2B5DA8", back_color="white").convert("RGB").resize((qr_s, qr_s))
    card.paste(qr_img, (qr_x, qr_y))

    # Center divider with dots
    cx = w // 2
    draw.line([(cx, 330), (cx, 560)], fill=(91, 142, 201), width=2)
    draw.ellipse([(cx - 5, 325), (cx + 5, 335)], fill=(91, 142, 201))
    draw.ellipse([(cx - 5, 555), (cx + 5, 565)], fill=(91, 142, 201))

    # Right: User photo or Eco placeholder
    ph_w, ph_h = 260, 250
    ph_x, ph_y = w - 48 - ph_w, 320
    draw.rounded_rectangle([(ph_x - 4, ph_y - 4), (ph_x + ph_w + 4, ph_y + ph_h + 4)], radius=18, outline=(91, 142, 201), width=2)
    if user_photo_bytes:
        try:
            u_img = Image.open(io.BytesIO(user_photo_bytes)).convert("RGB").resize((ph_w, ph_h))
            card.paste(u_img, (ph_x, ph_y))
        except Exception:
            draw.rounded_rectangle([(ph_x, ph_y), (ph_x + ph_w, ph_y + ph_h)], radius=14, fill=(10, 35, 18))
            _center_text(draw, ph_y + 105, "ECO", f_brand, (74, 222, 128), w)
    else:
        draw.rounded_rectangle([(ph_x, ph_y), (ph_x + ph_w, ph_y + ph_h)], radius=14, fill=(10, 35, 18))
        draw.ellipse([(ph_x + 45, ph_y + 40), (ph_x + ph_w - 45, ph_y + ph_h - 40)], outline=(74, 222, 128), width=10)

    # Bottom details
    _center_text(draw, 635, full_name[:30], f_name, (20, 25, 30), w)
    _center_text(draw, 682, "Stanford International School", f_info, (105, 115, 125), w)
    _center_text(draw, 714, (address or "Namangan shaxri, Chortoq tumani")[:38], f_info, (105, 115, 125), w)

    draw.line([(90, 765), (w - 90, 765)], fill=(225, 230, 235), width=2)

    issued = joined or date.today().strftime("%d.%m.%Y")
    _center_text(draw, 795, f"Berilgan sana: {issued}", f_info, (105, 115, 125), w)
    _center_text(draw, 830, "Amal qilish muddati: 12 oy", f_info, (105, 115, 125), w)
    _center_text(draw, 865, "QR kod olingan kundan boshlab", f_info, (105, 115, 125), w)
    _center_text(draw, 918, "Yashil Qadam  •  Eco Ulash Jamoasi", f_foot, (21, 99, 51), w)

    buf = io.BytesIO()
    card.save(buf, format="PNG")
    return buf.getvalue()


@router.message(F.text == "📊 Mening statistikam")
async def my_stats(message: Message):
    uid = message.from_user.id
    async with pg.connect() as db:
        async with db.execute(
            "SELECT full_name, eco_points, address, photo_id, joined_at FROM users WHERE user_id = ?",
            (uid,),
        ) as cur:
            u = await cur.fetchone()
        async with db.execute("SELECT COUNT(*) AS c FROM donations WHERE donor_id = ?", (uid,)) as cur:
            d_cnt = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) AS c FROM requests WHERE user_id = ?", (uid,)) as cur:
            r_cnt = (await cur.fetchone())["c"]

    name = (u["full_name"] if u and u["full_name"] else message.from_user.full_name) or "Foydalanuvchi"
    pts = (u["eco_points"] if u and u["eco_points"] is not None else 0)
    addr = (u["address"] if u and u["address"] else "") or ""
    joined_str = str(u["joined_at"])[:10] if u and u["joined_at"] else ""
    rank = get_eco_rank(pts)

    photo_bytes = None
    if u and u["photo_id"]:
        try:
            tg_file = await message.bot.get_file(u["photo_id"])
            buf = io.BytesIO()
            await message.bot.download_file(tg_file.file_path, buf)
            photo_bytes = buf.getvalue()
        except Exception:
            pass

    caption = (
        f"📊 <b>Sizning statistikangiz</b>\n\n"
        f"👤 Ism: <b>{name}</b>\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"🏅 Daraja: <b>{rank}</b>\n"
        f"🌱 Eco-ballar: <b>{pts}</b>\n"
        f"🎁 Ehsonlar: <b>{d_cnt}</b>\n"
        f"📋 So'rovlar: <b>{r_cnt}</b>"
    )
    png_bytes = build_qr_card(uid, name, pts, addr, joined_str, photo_bytes)
    await message.answer_photo(
        photo=BufferedInputFile(png_bytes, filename=f"ecoulash_{uid}.png"),
        caption=caption,
    )
