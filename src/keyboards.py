"""Inline & reply keyboard builders for Karkas Telegram Shop Bot."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛍 Каталог"), KeyboardButton(text="🧺 Корзина")],
            [KeyboardButton(text="🚀 Оставить заявку"), KeyboardButton(text="📞 Контакты")],
        ],
        resize_keyboard=True,
    )


def catalog_keyboard(products: list[dict]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"➕ {p['title']} — {p['price']:,} ₽".replace(",", " "),
                callback_data=f"add:{p['id']}",
            )
        ]
        for p in products
    ]
    rows.append([InlineKeyboardButton(text="🧺 Перейти в корзину", callback_data="open_cart")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def cart_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Оформить заказ", callback_data="checkout")],
            [InlineKeyboardButton(text="🗑 Очистить корзину", callback_data="clear_cart")],
        ]
    )
