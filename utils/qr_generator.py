import qrcode
import io
import os
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont


# ── SHRIFT YO'LI ──────────────────────────────────────────────────────────────
# Repo ichidagi fonts/ papkasidan oladi
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(BASE_DIR, "fonts")


def get_font(size: int, style: str = "regular"):
    names = {
        "black":   "Roboto-Black.ttf",
        "bold":    "Roboto-Bold.ttf",
        "regular": "Roboto-Regular.ttf",
    }
    path = os.path.join(FONTS_DIR, names.get(style, "Roboto-Regular.ttf"))
    if os.path.exists(path):
        try:
            return ImageFont.truetype(path, size)
        except Exception as e:
            print(f"[font] {e}")

    # Fallback - system shriftlar
    for fb in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]:
        if os.path.exists(fb):
            try:
                return ImageFont.truetype(fb, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ── YORDAMCHI ─────────────────────────────────────────────────────────────────

def tw(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0]


def th(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[3] - bb[1]


def center(draw, y, text, font, color, W):
    x = (W - tw(draw, text, font)) // 2
    draw.text((x, y), text, fill=color, font=font)
    return th(draw, text, font)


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


def crop_center(img, w, h):
    img    = img.convert("RGBA")
    sw, sh = img.size
    ratio  = max(w / sw, h / sh)
    nw, nh = int(sw * ratio), int(sh * ratio)
    img    = img.resize((nw, nh), Image.LANCZOS)
    left   = (nw - w) // 2
    top    = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


def paste_rounded(card, img, xy, size, radius=16):
    img  = crop_center(img, *size)
    mask = Image.new("L", size, 0)
    md   = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, fill=255)
    out  = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(img, mask=mask)
    card.paste(out, xy, out)


# ── ASOSIY FUNKSIYA ───────────────────────────────────────────────────────────

def generate_qr_card(user_id: int, full_name: str, phone: str,
                     birth_date: str, age, joined: str,
                     photo_id: str = "",
                     workplace: str = "",
                     location: str = "",
                     bot_token: str = "") -> io.BytesIO:

    W, H        = 800, 1100
    MARGIN      = 48
    GREEN_DARK  = (20,  100,  50)
    GREEN_MID   = (45,  160,  90)
    BLUE_TITLE  = (40,   90, 200)
    BLUE_BORDER = (80,  140, 210)
    GRAY        = (120, 120, 120)
    BLACK       = (25,   25,  25)
    WHITE       = (255, 255, 255)

    card = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(card)

    # Ramka
    for i in range(5):
        draw.rounded_rectangle(
            [i, i, W-i-1, H-i-1],
            radius=36-i, outline=BLUE_BORDER, width=1
        )

    # Shriftlar
    f_eco    = get_font(68, "black")
    f_yashil = get_font(36, "bold")
    f_ijt    = get_font(26, "regular")
    f_vol    = get_font(44, "bold")
    f_id     = get_font(28, "regular")
    f_name   = get_font(40, "bold")
    f_work   = get_font(28, "regular")
    f_info   = get_font(26, "regular")
    f_foot   = get_font(28, "bold")

    cy = 50

    # ECO ULASH
    center(draw, cy, "ECO ULASH", f_eco, GREEN_DARK, W)
    cy += 82

    # YASHIL QADAM
    center(draw, cy, "YASHIL QADAM", f_yashil, GREEN_MID, W)
    cy += 48

    # IJTIMOIY-EKOLOGIK HARAKAT
    center(draw, cy, "IJTIMOIY-EKOLOGIK HARAKAT", f_ijt, GRAY, W)
    cy += 40

    draw.line([(MARGIN, cy), (W-MARGIN, cy)], fill=(210, 225, 240), width=2)
    cy += 30

    # Volunteer | Ism
    first = full_name.split()[0] if full_name else "Foydalanuvchi"
    center(draw, cy, f"Volunteer  |  {first}", f_vol, BLUE_TITLE, W)
    cy += 56

    # ID
    center(draw, cy, f"ID {user_id}", f_id, GRAY, W)
    cy += 52

    # QR kod
    qr_url = f"https://ecoulashuz.netlify.app/?id={user_id}"
    qr     = qrcode.QRCode(version=4,
                            error_correction=qrcode.constants.ERROR_CORRECT_H,
                            box_size=8, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 90, 200), back_color="white").convert("RGB")
    QR_S   = 270
    qr_img = qr_img.resize((QR_S, QR_S), Image.LANCZOS)

    qr_x = MARGIN
    qr_y = cy
    pad  = 12

    draw.rounded_rectangle(
        [qr_x-pad, qr_y-pad, qr_x+QR_S+pad, qr_y+QR_S+pad],
        radius=16, fill=WHITE, outline=BLUE_BORDER, width=3
    )
    card.paste(qr_img, (qr_x, qr_y))

    # Vertikal chiziq
    sep_x  = W // 2 - 10
    dot_y1 = qr_y + 24
    dot_y2 = qr_y + QR_S - 24
    draw.line([(sep_x, dot_y1), (sep_x, dot_y2)], fill=BLUE_BORDER, width=2)
    r = 7
    draw.ellipse([sep_x-r, dot_y1-r, sep_x+r, dot_y1+r], fill=BLUE_BORDER)
    draw.ellipse([sep_x-r, dot_y2-r, sep_x+r, dot_y2+r], fill=BLUE_BORDER)

    # Foydalanuvchi rasmi
    ph_x    = sep_x + 28
    ph_w    = W - ph_x - MARGIN
    ph_h    = QR_S
    ph_size = (ph_w, ph_h)

    user_photo = download_photo(photo_id, bot_token) if photo_id and bot_token else None

    if user_photo:
        draw.rounded_rectangle(
            [ph_x-3, qr_y-3, ph_x+ph_w+3, qr_y+ph_h+3],
            radius=18, outline=BLUE_BORDER, width=2
        )
        paste_rounded(card, user_photo, (ph_x, qr_y), ph_size, radius=16)
    else:
        draw.rounded_rectangle(
            [ph_x, qr_y, ph_x+ph_w, qr_y+ph_h],
            radius=16, fill=(235, 243, 255), outline=BLUE_BORDER, width=2
        )
        nx = ph_x + (ph_w - tw(draw, "[ rasm ]", f_info)) // 2
        ny = qr_y + ph_h // 2 - 15
        draw.text((nx, ny), "[ rasm ]", fill=BLUE_BORDER, font=f_info)

    cy += QR_S + 38

    draw.line([(MARGIN, cy), (W-MARGIN, cy)], fill=(210, 225, 240), width=2)
    cy += 32

    # Ism Familiya
    center(draw, cy, full_name or "—", f_name, BLACK, W)
    cy += 52

    if workplace:
        center(draw, cy, workplace, f_work, GRAY, W)
        cy += 34

    if location:
        center(draw, cy, location, f_work, GRAY, W)
        cy += 34

    cy += 12
    draw.line([(MARGIN+100, cy), (W-MARGIN-100, cy)], fill=(220, 232, 248), width=1)
    cy += 30

    today = datetime.now().strftime("%d.%m.%Y")
    for line in [
        f"Berilgan sana: {joined or today}",
        "Amal qilish muddati: 12 oy",
        "QR kod olingan kundan boshlab",
    ]:
        center(draw, cy, line, f_info, GRAY, W)
        cy += 34

    cy += 20
    center(draw, cy, "Yashil Qadam  \u2022  Eco Ulash Jamoasi", f_foot, GREEN_DARK, W)

    buf = io.BytesIO()
    card.save(buf, format="PNG")
    buf.seek(0)
    return buf
