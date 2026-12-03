import qrcode
import io
from PIL import Image, ImageDraw, ImageFont
import urllib.parse


def generate_qr_card(user_id: int, full_name: str, phone: str,
                     birth_date: str, age, joined: str, photo_id: str = "") -> io.BytesIO:

    # QR kod ichiga URL + barcha ma'lumotlar + photo_id
    qr_url = "https://ecoulashgvuz.netlify.app/?id={}&name={}&phone={}&birth={}&age={}&joined={}&photo={}".format(
        user_id,
        urllib.parse.quote(full_name or ""),
        urllib.parse.quote(phone or ""),
        urllib.parse.quote(birth_date or ""),
        age or "",
        urllib.parse.quote(joined or ""),
        urllib.parse.quote(str(photo_id) if photo_id else "")
    )

    # QR kod
    qr = qrcode.QRCode(
        version=3,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=7,
        border=2,
    )
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#1a6b3c", back_color="white").convert("RGBA")
    qr_img = qr_img.resize((220, 220), Image.LANCZOS)

    # Card o'lchami
    W, H = 600, 360
    card = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(card)

    # --- Fon gradient (yashil chapdan oq o'ngga) ---
    for x in range(W):
        ratio = x / W
        r = int(26  + (255 - 26)  * ratio)
        g = int(107 + (255 - 107) * ratio)
        b = int(60  + (255 - 60)  * ratio)
        for y in range(H):
            draw.point((x, y), fill=(r, g, b, 255))

    # --- Oq content panel (o'ng tomonda) ---
    panel_x = 240
    panel = Image.new("RGBA", (W - panel_x - 10, H - 20), (255, 255, 255, 240))
    card.paste(panel, (panel_x, 10), panel)

    # --- QR kodni chap tomonga joylashtirish ---
    qr_x = (panel_x - 220) // 2
    qr_y = (H - 220) // 2
    card.paste(qr_img, (qr_x, qr_y))

    # QR atrofida yashil ramka
    draw.rectangle([qr_x - 4, qr_y - 4, qr_x + 224, qr_y + 224],
                   outline=(255, 255, 255, 180), width=3)

    # --- Matnlar (o'ng panel) ---
    draw2 = ImageDraw.Draw(card)

    tx = panel_x + 18
    ty = 24

    # Logo nomi
    draw2.text((tx, ty), "EcoUlash", fill="#1a6b3c")
    draw2.text((tx, ty + 22), "Rasmiy Guvohnoma", fill="#888888")

    # Yashil chiziq
    draw2.rectangle([tx, ty + 46, W - 18, ty + 48], fill="#2d9e5f")

    # Ma'lumotlar
    fields = [
        ("Ism:", full_name or "—"),
        ("Telefon:", phone or "—"),
        ("Tug'ilgan:", birth_date or "—"),
        ("Yosh:", str(age) + " yosh" if age else "—"),
        ("Ro'yxat:", joined or "—"),
        ("ID:", str(user_id)),
    ]

    fy = ty + 60
    for label, value in fields:
        draw2.text((tx, fy), label, fill="#999999")
        # Qiymat (uzun bo'lsa qisqartirish)
        val_short = value if len(value) <= 20 else value[:18] + ".."
        draw2.text((tx + 90, fy), val_short, fill="#1a1a1a")
        fy += 32

    # Pastki yashil chiziq + sayt
    draw2.rectangle([tx, H - 36, W - 18, H - 34], fill="#2d9e5f")
    draw2.text((tx, H - 28), "ecoulash.uz", fill="#2d9e5f")
    draw2.text((W - 120, H - 28), "✓ Tasdiqlangan", fill="#2d9e5f")

    # --- RGB ga o'tkazish ---
    final = Image.new("RGB", (W, H), (255, 255, 255))
    final.paste(card, mask=card.split()[3])

    buf = io.BytesIO()
    final.save(buf, format="PNG")
    buf.seek(0)
    return buf
