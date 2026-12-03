# EcoUlash Bot + Website

Telegram bot va veb-sayt eco-volunteering tashkiloti uchun.

## Xususiyatlar

### Telegram Bot
- Ro'yxatdan o'tish (ism, familiya, telefon, tug'ilgan sana, yosh, rasm)
- 2 kanal obunasini tekshirish (@ecoulash Telegram + Instagram)
- QR kod bilan ID karta generatsiyasi
- Foydalanuvchi ma'lumotlarini saqlash

### Veb-sayt
- QR kod orqali avtomatik login
- Sahifalar: Bosh sahifa, Ehson, So'rov, Buyumlar, Ko'ngillilar, Profil
- Admin panel (statistika, foydalanuvchilar ro'yxati)
- Railway API bilan integratsiya

## Deploy (Railway)

### Bot + API + Website birgalikda:

1. Railway.app ga kiring
2. GitHub reposini ulab qo'ying
3. Environment variables:
   - `BOT_TOKEN` - Telegram bot token
4. Deploy!

### URLs:
- **API**: `https://eco-ulash-production.up.railway.app/api/*`
- **Website**: `https://eco-ulash-production.up.railway.app/`

## Texnologiyalar

- **Bot**: aiogram 3.x
- **Database**: aiosqlite (SQLite)
- **API**: aiohttp
- **QR Generator**: qrcode + Pillow
- **Frontend**: Vanilla JS (SPA)

## Admin IDs

```python
ADMIN_IDS = ['7255094689', '8976038076']
```

## Autor

@detpolm_beep
