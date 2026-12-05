import qrcode
import io
import urllib.parse
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps


def download_photo(photo_id: str, bot_token: str) -> Image.Image | None:
    """Telegram dan foydalanuvchi rasmini yuklab olish"""
    try:
        # getFile API
        r = requests.get(
            f"https://api.telegram.org/bot{bot_token}/getFile",
            params={"file_id": photo_id},
            timeout=10
        )
        data = r.json()
        if not data.get("ok"):
            return None
        file_path = data["result"]["file_path"]

        # Rasmni yuklab olish
        img_r = requests.get(
            f"https://api.telegram.org/file/bot{bot_token}/{file_path}",
            timeout=10
        )
        img = Image.open(io.BytesIO(img_r.content)).convert("RGBA")
        return img
    except Exception:
        return None


def make_rounded_photo(img: Image.Image, size: tuple, radius: int = 20) -> Image.Image:
    """Rasmni yumaloq burchakli qilish"""
    img = img.resize(size, Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0], size[1]], radius=radius, fill=255)
    result = Image.new("RGBA", size, (0, 0, 0, 0))
    result.paste(img, mask=mask)
    return result


def generate_qr_card(user_id: int, full_name: str, phone: str,
                     birth_date: str, age, joined: str,
                     photo_id: str = "",
                     workplace: str = "",
                     location: str = "",
                     bot_token: str = "") -> io.BytesIO:

    # ── O'LCHAMLAR ────────────────────────────────────────────────────────────
    W, H = 700, 950
    MARGIN = 36
    GREEN_DARK  = (26,  107, 60)
    GREEN_MID   = (45,  158, 95)
    BLUE_TITLE  = (30,  80,  180)
    BORDER_BLUE = (70,  130, 200)
    GRAY_TEXT   = (100, 100, 100)
    BLACK       = (20,  20,  20)
    WHITE       = (255, 255, 255)

    # ── ASOSIY KARTА ─────────────────────────────────────────────────────────
    card = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(card)

    # Tashqi ko'k-yashil ramka
    for i in range(5):
        draw.rounded_rectangle(
            [i, i, W - i, H - i],
            radius=28 - i,
            outline=BORDER_BLUE,
            width=1
        )

    # ── SHRIFT ────────────────────────────────────────────────────────────────
    try:
        font_big    = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        font_mid    = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        font_small  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        font_tiny   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        font_bold   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        font_name   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
    except Exception:
        font_big   = ImageFont.load_default()
        font_mid   = font_big
        font_small = font_big
        font_tiny  = font_big
        font_bold  = font_big
        font_name  = font_big

    # ── SARLAVHA ─────────────────────────────────────────────────────────────
    cy = 44

    # ECO ULASH
    text = "ECO ULASH"
    bbox = draw.textbbox((0, 0), text, font=font_big)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), text, fill=GREEN_DARK, font=font_big)
    cy += 54

    # YASHIL QADAM
    text = "YASHIL QADAM"
    bbox = draw.textbbox((0, 0), text, font=font_mid)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), text, fill=GREEN_MID, font=font_mid)
    cy += 36

    # IJTIMOIY-EKOLOGIK HARAKAT
    text = "IJTIMOIY-EKOLOGIK HARAKAT"
    bbox = draw.textbbox((0, 0), text, font=font_small)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), text, fill=GRAY_TEXT, font=font_small)
    cy += 36

    # Ajratuvchi chiziq
    draw.line([(MARGIN + 10, cy), (W - MARGIN - 10, cy)], fill=(200, 220, 240), width=2)
    cy += 22

    # Volunteer | Ism
    first_name = full_name.split()[0] if full_name else "Foydalanuvchi"
    vol_text = f"Volunteer  |  {first_name}"
    bbox = draw.textbbox((0, 0), vol_text, font=font_mid)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), vol_text, fill=BLUE_TITLE, font=font_mid)
    cy += 38

    # ID
    id_text = f"ID {user_id}"
    bbox = draw.textbbox((0, 0), id_text, font=font_small)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), id_text, fill=GRAY_TEXT, font=font_small)
    cy += 42

    # ── QR KOD + RASM QATORI ─────────────────────────────────────────────────
    # QR kod yaratish
    qr_url = f"https://ecoulashuz.netlify.app/?id={user_id}"
    qr = qrcode.QRCode(
        version=4,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=7,
        border=2
    )
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=BORDER_BLUE, back_color="white").convert("RGB")
    qr_size = 240
    qr_img = qr_img.resize((qr_size, qr_size), Image.LANCZOS)

    # QR atrofida ko'k ramka
    qr_x = MARGIN + 20
    qr_y = cy
    # Ko'k ramkali oq fon
    qr_bg = Image.new("RGB", (qr_size + 16, qr_size + 16), WHITE)
    qr_draw = ImageDraw.Draw(qr_bg)
    qr_draw.rounded_rectangle([0, 0, qr_size + 15, qr_size + 15],
                                radius=12, outline=BORDER_BLUE, width=3)
    card.paste(qr_bg, (qr_x - 8, qr_y - 8))
    card.paste(qr_img, (qr_x, qr_y))

    # Ajratuvchi vertikal chiziq (o'rtada)
    mid_x = W // 2 - 10
    dot_y1 = cy + 20
    dot_y2 = cy + qr_size - 20
    draw.line([(mid_x, dot_y1), (mid_x, dot_y2)], fill=BORDER_BLUE, width=2)
    # Nuqtalar
    draw.ellipse([mid_x - 5, dot_y1 - 5, mid_x + 5, dot_y1 + 5], fill=BORDER_BLUE)
    draw.ellipse([mid_x - 5, dot_y2 - 5, mid_x + 5, dot_y2 + 5], fill=BORDER_BLUE)

    # Foydalanuvchi rasmi
    photo_x = mid_x + 30
    photo_w = W - photo_x - MARGIN - 10
    photo_h = qr_size
    photo_size = (photo_w, photo_h)

    user_photo = None
    if photo_id and bot_token:
        user_photo = download_photo(photo_id, bot_token)

    if user_photo:
        # Rasmni crop qilish (to'g'ri nisbat)
        src_w, src_h = user_photo.size
        ratio = min(src_w / photo_w, src_h / photo_h)
        new_w = int(photo_w * ratio)
        new_h = int(photo_h * ratio)
        offset_x = (src_w - new_w) // 2
        offset_y = (src_h - new_h) // 2
        user_photo = user_photo.crop((offset_x, offset_y, offset_x + new_w, offset_y + new_h))
        rounded = make_rounded_photo(user_photo, photo_size, radius=16)
        card.paste(rounded, (photo_x, qr_y), rounded)
    else:
        # Default avatar
        avatar = Image.new("RGBA", photo_size, (230, 240, 255, 255))
        av_draw = ImageDraw.Draw(avatar)
        av_draw.rounded_rectangle([0, 0, photo_w, photo_h], radius=16,
                                   outline=BORDER_BLUE, width=2)
        av_draw.text((photo_w // 2 - 20, photo_h // 2 - 20), "👤",
                     font=ImageFont.load_default(), fill=GRAY_TEXT)
        card.paste(avatar, (photo_x, qr_y))

    cy += qr_size + 32

    # Ajratuvchi chiziq
    draw.line([(MARGIN + 10, cy), (W - MARGIN - 10, cy)], fill=(200, 220, 240), width=2)
    cy += 26

    # ── ISM FAMILIYA ─────────────────────────────────────────────────────────
    bbox = draw.textbbox((0, 0), full_name or "—", font=font_name)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), full_name or "—", fill=BLACK, font=font_name)
    cy += 42

    # Maktab / ish joyi
    if workplace:
        bbox = draw.textbbox((0, 0), workplace, font=font_small)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, cy), workplace, fill=GRAY_TEXT, font=font_small)
        cy += 30

    # Hudud
    if location:
        bbox = draw.textbbox((0, 0), location, font=font_small)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, cy), location, fill=GRAY_TEXT, font=font_small)
        cy += 36

    # Ajratuvchi chiziq
    draw.line([(MARGIN + 60, cy), (W - MARGIN - 60, cy)], fill=(210, 225, 240), width=1)
    cy += 26

    # ── SANA MA'LUMOTLARI ─────────────────────────────────────────────────────
    today = datetime.now().strftime("%d.%m.%Y")

    info_lines = [
        f"Berilgan sana: {joined or today}",
        "Amal qilish muddati: 12 oy",
        "QR kod olingan kundan boshlab",
    ]

    for line in info_lines:
        bbox = draw.textbbox((0, 0), line, font=font_tiny)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, cy), line, fill=GRAY_TEXT, font=font_tiny)
        cy += 26

    cy += 10

    # ── PASTKI FOOTER ─────────────────────────────────────────────────────────
    footer = "Yashil Qadam  •  Eco Ulash Jamoasi"
    bbox = draw.textbbox((0, 0), footer, font=font_bold)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, cy), footer, fill=GREEN_DARK, font=font_bold)

    # ── SAQLASH ───────────────────────────────────────────────────────────────
    buf = io.BytesIO()
    card.save(buf, format="PNG", quality=95)
    buf.seek(0)
    return buf
