from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from utils.languages import t


def lang_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang:uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
    )
    return builder.as_markup()


def main_menu(lang: str = "uz", is_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=t(lang, "btn_donate")),
        KeyboardButton(text=t(lang, "btn_request")),
    )
    builder.row(
        KeyboardButton(text=t(lang, "btn_items")),
        KeyboardButton(text=t(lang, "btn_volunteer")),
    )
    builder.row(
        KeyboardButton(text=t(lang, "btn_stats")),
        KeyboardButton(text=t(lang, "btn_about")),
    )
    builder.row(
        KeyboardButton(text=t(lang, "btn_profile")),
        KeyboardButton(text=t(lang, "btn_contact")),
    )
    builder.row(
        KeyboardButton(text="📋 Volontyorlik anketasi"),
    )
    builder.row(
        KeyboardButton(text=t(lang, "btn_website")),
    )
    if is_admin:
        builder.row(
            KeyboardButton(text="⚙️ Admin panel"),
        )
    return builder.as_markup(resize_keyboard=True)


def admin_menu(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    # 1-qator: Statistika va foydalanuvchilar
    builder.row(
        KeyboardButton(text="📊 Statistika"),
        KeyboardButton(text="👥 Foydalanuvchilar"),
    )
    # 2-qator: Volontyorlik (ENG MUHIM TUGMA)
    builder.row(
        KeyboardButton(text="🙋 Volontyorlar bo'lmoqchilar"),
    )
    # 3-qator: Ehson va So'rovlar
    builder.row(
        KeyboardButton(text="🎁 Ehsonlar"),
        KeyboardButton(text="📋 So'rovlar"),
    )
    # 4-qator: Buyumlar va Ko'ngillilar
    builder.row(
        KeyboardButton(text="📦 Buyumlar"),
        KeyboardButton(text="🌿 Ko'ngillilar"),
    )
    # 5-qator: Xabar yuborish
    builder.row(
        KeyboardButton(text="📢 Hammaga xabar"),
    )
    # 6-qator: Orqaga
    builder.row(
        KeyboardButton(text="🏠 Asosiy menyu"),
    )
    return builder.as_markup(resize_keyboard=True)


def phone_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=t(lang, "share_phone_btn"), request_contact=True))
    builder.add(KeyboardButton(text=t(lang, "btn_cancel")))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def cancel_button(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=t(lang, "btn_cancel")))
    return builder.as_markup(resize_keyboard=True)


def subscribe_kb(lang: str = "uz",
                 tg_channel: str = "@ecoulash",
                 instagram_url: str = "https://www.instagram.com/ecoulash") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t(lang, "subscribe_tg_channel"),
        url="https://t.me/ecoulash"
    ))
    builder.row(InlineKeyboardButton(
        text=t(lang, "subscribe_instagram"),
        url=instagram_url
    ))
    builder.row(InlineKeyboardButton(
        text=t(lang, "check_btn"),
        callback_data="check_sub"
    ))
    return builder.as_markup()


def confirm_kb(action: str, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "confirm_yes"), callback_data="confirm_{}".format(action)),
        InlineKeyboardButton(text=t(lang, "confirm_no"), callback_data="cancel_{}".format(action)),
    )
    return builder.as_markup()


def broadcast_target_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="👥 Hamma foydalanuvchilarga", callback_data="broadcast_all"))
    builder.row(InlineKeyboardButton(text="🙋 Ko'ngillilarga", callback_data="broadcast_volunteers"))
    builder.row(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="broadcast_cancel"))
    return builder.as_markup()
