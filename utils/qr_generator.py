import qrcode
import io
import os
import urllib.parse
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps


# ── SHRIFT YUKLASH ────────────────────────────────────────────────────────────

def get_font(size: int, bold: bool = False):
    """Shrift yuklash - bir necha joydan qidiradi"""
    font_paths_bold = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    font_paths_regular = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:/Windows/Fonts/arial.ttf",
    ]
    paths = font_paths_bold if bold else font_paths_regular
    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def center_text(draw, y, text, font, color, W):
    """Matnni markazga joylashtirish"""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, y), text, fill=color, font=font)
    return bbox[3] - bbox[1]  # height


def download_photo(photo_id: str, bot_token: str):
    """Telegram dan foydalanuvchi rasmini yuklab olish"""
    if not photo_id or not bot_token:
        return None
    try:
        # getFile
        r = requests.get(
            f"https://api.telegram.org/bot{bot_token}/getFile",
            params={"file_id": photo_id},
            timeout=15
        )
        data = r.json()
        if not data.get("ok"):
            return None
        file_path = data["result"]["file_path"]

        # Rasmni yuklab olish
        img_r = requests.get(
            f"https://api.telegram.org/file/bot{bot_token}/{file_path}",
            timeout=15
        )
        if img_r.status_code != 200:
            return None
        img = Image.open(io.BytesIO(img_r.content)).convert("RGBA")
        return img
    except Exception as e:
        print(f"Photo download error: {e}")
        return None


def make_rounded(img: Image.Image, size: tuple, radius: int = 16) -> Image.Image:
    """Rasmni yumaloq burchakli qilish"""
    img = img.resize(size, Image.LANCZOS).convert("RGBA")
    # Crop - markaz
    src_w, src_h = img.size
    ratio = max(size[0] / src_w, size[1] / src_h)
    new_w = int(src_w * ratio)
    new_h = int(src_h * ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - size[0]) // 2
    top  = (new_h - size[1]) // 2
    img  = img.crop((left, top, left + size[0], top + size[1]))

    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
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
    W, H       = 700, 980
    MARGIN     = 40

    # Ranglar
    GREEN_DARK  = (26,  107,  60)
    GREEN_MID   = (45,  158,  95)
    BLUE        = (50,  100, 180)
    BLUE_LIGHT  = (70,  130, 200)
    GRAY        = (120, 120, 120)
    BLACK       = (30,   30,  30)
    WHITE       = (255, 255, 255)
    BG          = (248, 251, 255)

    # ── KARTA ─────────────────────────────────────────────────────────────────
    card = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(card)

    # Fon
    draw.rectangle([0, 0, W, H], fill=BG)

    # Tashqi ramka (ko'k-yashil)
    for i in range(4):
        c = tuple(int(BLUE_LIGHT[j] + (GREEN_MID[j] - BLUE_LIGHT[j]) * i / 4) for j in range(3))
        draw.rounded_rectangle([i, i, W-i-1, H-i-1], radius=30-i, outline=c, width=1)

    # ── SHRIFTLAR ─────────────────────────────────────────────────────────────
    f_title  = get_font(46, bold=True)
    f_sub    = get_font(26, bold=True)
    f_mid    = get_font(22, bold=False)
    f_name   = get_font(34, bold=True)
    f_info   = get_font(20, bold=False)
    f_footer = get_font(22, bold=True)

    cy = 44

    # ── ECO ULASH ─────────────────────────────────────────────────────────────
    center_text(draw, cy, "ECO ULASH", f_title, GREEN_DARK, W)
    cy += 58

    # ── YASHIL QADAM ─────────────────────────────────────────────────────────
    center_text(draw, cy, "YASHIL QADAM", f_sub, GREEN_MID, W)
    cy += 36

    # ── IJTIMOIY-EKOLOGIK HARAKAT ─────────────────────────────────────────────
    center_text(draw, cy, "IJTIMOIY-EKOLOGIK HARAKAT", f_mid, GRAY, W)
    cy += 32

    # Ajratuvchi chiziq
    draw.line([(MARGIN + 20, cy), (W - MARGIN - 20, cy)], fill=(200, 215, 240), width=2)
    cy += 24

    # ── Volunteer | Ism ───────────────────────────────────────────────────────
    first_name = full_name.split()[0] if full_name else "Foydalanuvchi"
    center_text(draw, cy, f"Volunteer  |  {first_name}", f_sub, BLUE, W)
    cy += 40

    # ── ID ────────────────────────────────────────────────────────────────────
    center_text(draw, cy, f"ID {user_id}", f_mid, GRAY, W)
    cy += 44

    # ── QR KOD + RASM ─────────────────────────────────────────────────────────
    # QR kod
    qr_url = f"https://ecoulashuz.netlify.app/?id={user_id}"
    qr = qrcode.QRCode(version=4, error_correction=qrcode.constants.ERROR_CORRECT_H,
                       box_size=7, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_pil = qr.make_image(fill_color=BLUE, back_color="white").convert("RGB")
    qr_size = 240
    qr_pil  = qr_pil.resize((qr_size, qr_size), Image.LANCZOS)

    qr_x = MARGIN + 10
    qr_y = cy

    # QR ko'k ramkali oq fon
    pad = 10
    draw.rounded_rectangle(
        [qr_x - pad, qr_y - pad, qr_x + qr_size + pad, qr_y + qr_size + pad],
        radius=14, outline=BLUE_LIGHT, width=3, fill=WHITE
    )
    card.paste(qr_pil, (qr_x, qr_y))

    # Vertikal ajratuvchi chiziq (o'rtada)
    mid_x  = W // 2 - 5
    dot_y1 = qr_y + 20
    dot_y2 = qr_y + qr_size - 20
    draw.line([(mid_x, dot_y1), (mid_x, dot_y2)], fill=BLUE_LIGHT, width=2)
    r = 6
    draw.ellipse([mid_x-r, dot_y1-r, mid_x+r, dot_y1+r], fill=BLUE_LIGHT)
    draw.ellipse([mid_x-r, dot_y2-r, mid_x+r, dot_y2+r], fill=BLUE_LIGHT)

    # Foydalanuvchi rasmi (o'ng tomonda)
    photo_x = mid_x + 25
    photo_w = W - photo_x - MARGIN - 5
    photo_h = qr_size
    photo_size = (photo_w, photo_h)

    user_photo = None
    if photo_id and bot_token:
        user_photo = download_photo(photo_id, bot_token)

    if user_photo:
        rounded = make_rounded(user_photo, photo_size, radius=14)
        # Ramka
        draw.rounded_rectangle(
            [photo_x - 2, qr_y - 2, photo_x + photo_w + 2, qr_y + photo_h + 2],
            radius=16, outline=BLUE_LIGHT, width=2
        )
        card.paste(rounded, (photo_x, qr_y), rounded)
    else:
        # Bo'sh joy - ko'k ramkali
        draw.rounded_rectangle(
            [photo_x, qr_y, photo_x + photo_w, qr_y + photo_h],
            radius=14, outline=BLUE_LIGHT, width=2, fill=(235, 243, 255)
        )
        # Markazga kichik belgi
        center_text(draw, qr_y + photo_h // 2 - 15, "[ rasm ]", f_info, BLUE_LIGHT, W)

    cy += qr_size + 32

    # ── AJRATUVCHI ────────────────────────────────────────────────────────────
    draw.line([(MARGIN + 20, cy), (W - MARGIN - 20, cy)], fill=(200, 215, 240), width=2)
    cy += 26

    # ── ISM FAMILIYA ─────────────────────────────────────────────────────────
    center_text(draw, cy, full_name or "—", f_name, BLACK, W)
    cy += 46

    # ── MAKTAB / ISH JOYI ─────────────────────────────────────────────────────
    if workplace:
        center_text(draw, cy, workplace, f_info, GRAY, W)
        cy += 28

    # ── HUDUD ─────────────────────────────────────────────────────────────────
    if location:
        center_text(draw, cy, location, f_info, GRAY, W)
        cy += 28

    cy += 10

    # ── AJRATUVCHI ────────────────────────────────────────────────────────────
    draw.line([(MARGIN + 80, cy), (W - MARGIN - 80, cy)], fill=(210, 225, 240), width=1)
    cy += 26

    # ── SANA MA'LUMOTLARI ─────────────────────────────────────────────────────
    today = datetime.now().strftime("%d.%m.%Y")
    for line in [
        f"Berilgan sana: {joined or today}",
        "Amal qilish muddati: 12 oy",
        "QR kod olingan kundan boshlab",
    ]:
        center_text(draw, cy, line, f_info, GRAY, W)
        cy += 28

    cy += 16

    # ── FOOTER ────────────────────────────────────────────────────────────────
    center_text(draw, cy, "Yashil Qadam  *  Eco Ulash Jamoasi", f_footer, GREEN_DARK, W)

    # ── SAQLASH ───────────────────────────────────────────────────────────────
    buf = io.BytesIO()
    card.save(buf, format="PNG")
    buf.seek(0)
    return buf
