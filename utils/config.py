import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_IDS: list[int] = [
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
]

# Obuna bo'lishi kerak bo'lgan kanallar
TELEGRAM_CHANNEL = os.getenv("TELEGRAM_CHANNEL", "@ecoulash")
INSTAGRAM_URL    = os.getenv("INSTAGRAM_URL",    "https://www.instagram.com/ecoulash?utm_source=ig_web_button_share_sheet&evlk=ZDNlZDc0MzIxNw==")

if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN topilmadi! .env faylini tekshiring.")
