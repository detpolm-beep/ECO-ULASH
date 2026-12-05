import qrcode
import io
import os
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont


def get_font(size: int, bold: bool = False):
    paths_bold = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    paths_reg = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in (paths_bold if bold else paths_reg):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def download_photo(photo_id: str, bot_token: str):
    if not photo_id or not bot_token:
        return None
    try:
        r = requests.get(
            f"https://api.telegram.org/bot{bot_token}/getFile",
            params={"file_id": photo_id}, timeout=15
        )
        d = r.json()
        if not d.get("ok"):
            return None
        file_path = d["result"]["file_path"]
        r2 = requests.get(
            f"https://api.telegram.org/file/bot{bot_token}/{file_path}",
            timeout=15
        )
        if r2.status_code != 200:
            return None
        return Image.open(io.BytesIO(r2.content)).convert("RGBA")
    except Exception as e:
        print(f"[photo] {e}")
        return None


def crop_center(img: Image.Image, w: int, h: int) -> Image.Image:
    img = img.convert("RGBA")
    sw, sh = img.size
    ratio  = max(w / sw, h / sh)
    nw, nh = int(sw * ratio), int(sh * ratio)
    img    = img.resize((nw, nh), Image.LANCZOS)
    left   = (nw - w) // 2
    top    = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


def rounded_paste(card: Image.Image, img: Image.Image,
                  xy: tuple, size: tuple, radius: int = 16):
    img    = crop_center(img, *size)
    mask   = Image.new("L", size, 0)
    md     = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, fill=255)
    result = Image.new("RGBA", size, (0, 0, 0, 0))
    result.paste(img, mask=mask)
    card.paste(result, xy, result)


def txt_w(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0]


def center(draw, y, text, font, color, W):
    x = (W - txt_w(draw, text, font)) // 2
    draw.text((x, y), text, fill=color, font=font)
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[3] - bb[1]


def generate_qr_card(user_id: int, full_name: str, phone: str,
                     birth_date: str, age, joined: str,
                     photo_id: str = "",
                     workplace: str = "",
                     location: str = "",
                     bot_token: str = "") -> io.BytesIO:

    # ── RANGLAR ──────────────────────────────────────────────────────────────
    W, H         = 700, 980
    MARGIN       = 44
    GREEN_DARK   = (20,  100,  50)
    GREEN_MID    = (40,  160,  90)
    BLUE_TITLE   = (40,   90, 200)
    BLUE_BORDER  = (80,  140, 210)
    GRAY         = (130, 130, 130)
    BLACK        = (25,   25,  25)
    WHITE        = (255, 255, 255)

    # ── KARTA ────────────────────────────────────────────────────────────────
    card = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(card)

    # Tashqi ramka - ko'k
    for i in range(5):
        draw.rounded_rectangle(
            [i, i, W-i-1, H-i-1],
            radius=32-i, outline=BLUE_BORDER, width=1
        )

    # ── SHRIFTLAR ─────────────────────────────────────────────────────────────
    f_eco   = get_font(52, bold=True)   # ECO ULASH
    f_yashil= get_font(28, bold=True)   # YASHIL QADAM
    f_ijt   = get_font(20, bold=False)  # IJTIMOIY-EKOLOGIK HARAKAT
    f_vol   = get_font(34, bold=True)   # Volunteer | Ism
    f_id    = get_font(22, bold=False)  # ID
    f_name  = get_font(32, bold=True)   # Ism Familiya
    f_work  = get_font(22, bold=False)  # Maktab
    f_info  = get_font(20, bold=False)  # Sana
    f_foot  = get_font(22, bold=True)   # Footer

    cy = 42

    # ── ECO ULASH ─────────────────────────────────────────────────────────────
    center(draw, cy, "ECO ULASH", f_eco, GREEN_DARK, W)
    cy += 62

    # ── YASHIL QADAM ──────────────────────────────────────────────────────────
    center(draw, cy, "YASHIL QADAM", f_yashil, GREEN_MID, W)
    cy += 36

    # ── IJTIMOIY-EKOLOGIK HARAKAT ─────────────────────────────────────────────
    center(draw, cy, "IJTIMOIY-EKOLOGIK HARAKAT", f_ijt, GRAY, W)
    cy += 32

    # Ajratuvchi
    draw.line([(MARGIN, cy), (W-MARGIN, cy)], fill=(210, 225, 240), width=2)
    cy += 24

    # ── Volunteer | Ism ───────────────────────────────────────────────────────
    first = full_name.split()[0] if full_name else "Foydalanuvchi"
    center(draw, cy, f"Volunteer  |  {first}", f_vol, BLUE_TITLE, W)
    cy += 44

    # ── ID ────────────────────────────────────────────────────────────────────
    center(draw, cy, f"ID {user_id}", f_id, GRAY, W)
    cy += 44

    # ── QR KOD YARATISH ───────────────────────────────────────────────────────
    qr_url = f"https://ecoulashuz.netlify.app/?id={user_id}"
    qr     = qrcode.QRCode(version=4,
                            error_correction=qrcode.constants.ERROR_CORRECT_H,
                            box_size=7, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 90, 200), back_color="white").convert("RGB")
    QR_S   = 240
    qr_img = qr_img.resize((QR_S, QR_S), Image.LANCZOS)

    # QR joylashuvi (chapda)
    qr_x = MARGIN
    qr_y = cy

    # QR oq fon + ko'k ramka
    pad = 10
    draw.rounded_rectangle(
        [qr_x-pad, qr_y-pad, qr_x+QR_S+pad, qr_y+QR_S+pad],
        radius=14, fill=WHITE, outline=BLUE_BORDER, width=3
    )
    card.paste(qr_img, (qr_x, qr_y))

    # Vertikal ajratuvchi chiziq
    sep_x  = W // 2 - 10
    dot_y1 = qr_y + 20
    dot_y2 = qr_y + QR_S - 20
    draw.line([(sep_x, dot_y1), (sep_x, dot_y2)], fill=BLUE_BORDER, width=2)
    r = 6
    draw.ellipse([sep_x-r, dot_y1-r, sep_x+r, dot_y1+r], fill=BLUE_BORDER)
    draw.ellipse([sep_x-r, dot_y2-r, sep_x+r, dot_y2+r], fill=BLUE_BORDER)

    # Foydalanuvchi rasmi (o'ngda)
    ph_x = sep_x + 24
    ph_w = W - ph_x - MARGIN
    ph_h = QR_S
    ph_size = (ph_w, ph_h)

    user_photo = download_photo(photo_id, bot_token) if photo_id and bot_token else None

    if user_photo:
        # Ramka
        draw.rounded_rectangle(
            [ph_x-3, qr_y-3, ph_x+ph_w+3, qr_y+ph_h+3],
            radius=16, outline=BLUE_BORDER, width=2
        )
        rounded_paste(card, user_photo, (ph_x, qr_y), ph_size, radius=14)
    else:
        # Bo'sh joy
        draw.rounded_rectangle(
            [ph_x, qr_y, ph_x+ph_w, qr_y+ph_h],
            radius=14, fill=(235, 243, 255), outline=BLUE_BORDER, width=2
        )
        # Markazga matn
        no_txt = "[ rasm ]"
        nx = ph_x + (ph_w - txt_w(draw, no_txt, f_info)) // 2
        ny = qr_y + ph_h // 2 - 12
        draw.text((nx, ny), no_txt, fill=BLUE_BORDER, font=f_info)

    cy += QR_S + 32

    # Ajratuvchi
    draw.line([(MARGIN, cy), (W-MARGIN, cy)], fill=(210, 225, 240), width=2)
    cy += 28

    # ── ISM FAMILIYA ──────────────────────────────────────────────────────────
    center(draw, cy, full_name or "—", f_name, BLACK, W)
    cy += 44

    # ── MAKTAB / ISH JOYI ─────────────────────────────────────────────────────
    if workplace:
        center(draw, cy, workplace, f_work, GRAY, W)
        cy += 28

    # ── HUDUD ─────────────────────────────────────────────────────────────────
    if location:
        center(draw, cy, location, f_work, GRAY, W)
        cy += 28

    cy += 10

    # Ajratuvchi ingichka
    draw.line([(MARGIN+80, cy), (W-MARGIN-80, cy)], fill=(220, 230, 245), width=1)
    cy += 26

    # ── SANA MA'LUMOTLARI ─────────────────────────────────────────────────────
    today = datetime.now().strftime("%d.%m.%Y")
    for line in [
        f"Berilgan sana: {joined or today}",
        "Amal qilish muddati: 12 oy",
        "QR kod olingan kundan boshlab",
    ]:
        center(draw, cy, line, f_info, GRAY, W)
        cy += 28

    cy += 18

    # ── FOOTER ────────────────────────────────────────────────────────────────
    center(draw, cy, "Yashil Qadam  \u2022  Eco Ulash Jamoasi", f_foot, GREEN_DARK, W)

    # ── SAQLASH ───────────────────────────────────────────────────────────────
    buf = io.BytesIO()
    card.save(buf, format="PNG")
    buf.seek(0)
    return buf
