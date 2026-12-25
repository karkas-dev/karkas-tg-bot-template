"""Karkas Telegram Shop & Lead Bot — modular aiogram 3 + SQLite application."""

from __future__ import annotations

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from dotenv import load_dotenv

from src.db import ShopDB
from src.keyboards import cart_keyboard, catalog_keyboard, main_menu

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")
DB_PATH = os.getenv("DB_PATH", "shop.db")

db = ShopDB(DB_PATH)
router = Router()


class LeadForm(StatesGroup):
    name = State()
    task = State()
    contact = State()


class CheckoutForm(StatesGroup):
    contact = State()


def _format_cart(user_id: int) -> str:
    items = db.get_cart(user_id)
    if not items:
        return "Ваша корзина пока пуста. Откройте каталог 👇"
    lines = ["🧺 <b>Ваша корзина:</b>\n"]
    total = 0
    for i in items:
        total += i["subtotal"]
        lines.append(f"• {i['title']} ×{i['qty']} — {i['subtotal']:,} ₽".replace(",", " "))
    lines.append(f"\n<b>Итого: {total:,} ₽</b>".replace(",", " "))
    return "\n".join(lines)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "👋 <b>Karkas Shop Bot</b>\n\n"
        "Каталог услуг, корзина, оформление заказа и сбор брифов.\n"
        "Выберите действие в меню ниже:",
        reply_markup=main_menu(),
        parse_mode="HTML",
    )


@router.message(F.text == "🛍 Каталог")
async def show_catalog(message: Message) -> None:
    products = db.list_products()
    text = "🛍 <b>Каталог решений Karkas:</b>\n\n" + "\n".join(
        f"<b>{p['title']}</b> — {p['price']:,} ₽\n<i>{p['description']}</i>\n".replace(",", " ")
        for p in products
    )
    await message.answer(text, reply_markup=catalog_keyboard(products), parse_mode="HTML")


@router.callback_query(F.data.startswith("add:"))
async def cb_add(query: CallbackQuery) -> None:
    product_id = int(query.data.split(":")[1])
    product = db.get_product(product_id)
    if not product:
        await query.answer("Позиция не найдена", show_alert=True)
        return
    db.add_to_cart(query.from_user.id, product_id)
    await query.answer(f"Добавлено: {product['title']}")


@router.callback_query(F.data == "open_cart")
async def cb_open_cart(query: CallbackQuery) -> None:
    items = db.get_cart(query.from_user.id)
    await query.message.answer(
        _format_cart(query.from_user.id),
        reply_markup=cart_keyboard() if items else None,
        parse_mode="HTML",
    )
    await query.answer()


@router.message(F.text == "🧺 Корзина")
async def show_cart(message: Message) -> None:
    items = db.get_cart(message.from_user.id)
    await message.answer(
        _format_cart(message.from_user.id),
        reply_markup=cart_keyboard() if items else None,
        parse_mode="HTML",
    )


@router.callback_query(F.data == "clear_cart")
async def cb_clear_cart(query: CallbackQuery) -> None:
    db.clear_cart(query.from_user.id)
    await query.message.edit_text("Корзина очищена.")
    await query.answer()


@router.callback_query(F.data == "checkout")
async def cb_checkout(query: CallbackQuery, state: FSMContext) -> None:
    if not db.get_cart(query.from_user.id):
        await query.answer("Корзина пуста", show_alert=True)
        return
    await state.set_state(CheckoutForm.contact)
    await query.message.answer("Укажите контакт для подтверждения заказа (Telegram / телефон):")
    await query.answer()


@router.message(CheckoutForm.contact)
async def finish_checkout(message: Message, state: FSMContext, bot: Bot) -> None:
    order = db.create_order(message.from_user.id, message.text.strip())
    await state.clear()
    await message.answer(
        f"✅ Заказ <b>#{order['id']}</b> принят на сумму <b>{order['total']:,} ₽</b>.\n"
        "Свяжемся в течение дня!".replace(",", " "),
        reply_markup=main_menu(),
        parse_mode="HTML",
    )
    if ADMIN_CHAT_ID:
        await bot.send_message(
            int(ADMIN_CHAT_ID),
            f"🆕 Заказ #{order['id']} · {order['total']:,} ₽\nКонтакт: {order['contact']}\n{order['items_text']}".replace(",", " "),
        )


@router.message(F.text == "🚀 Оставить заявку")
async def lead_start(message: Message, state: FSMContext) -> None:
    await state.set_state(LeadForm.name)
    await message.answer("Как вас зовут?")


@router.message(LeadForm.name)
async def lead_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(LeadForm.task)
    await message.answer("Коротко опишите задачу:")


@router.message(LeadForm.task)
async def lead_task(message: Message, state: FSMContext) -> None:
    await state.update_data(task=message.text.strip())
    await state.set_state(LeadForm.contact)
    await message.answer("Контакт для связи:")


@router.message(LeadForm.contact)
async def lead_contact(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    lead_id = db.save_lead(message.from_user.id, data["name"], data["task"], message.text.strip())
    await message.answer(f"Спасибо! Заявка #{lead_id} сохранена.", reply_markup=main_menu())
    if ADMIN_CHAT_ID:
        await bot.send_message(
            int(ADMIN_CHAT_ID),
            f"📩 Заявка #{lead_id}\nИмя: {data['name']}\nЗадача: {data['task']}\nКонтакт: {message.text.strip()}",
        )


@router.message(F.text == "📞 Контакты")
async def show_contacts(message: Message) -> None:
    await message.answer("Сайт: https://karkas-dev.github.io\nTelegram: @ne_dosyp")


@router.message(Command("orders"))
async def admin_orders(message: Message) -> None:
    if ADMIN_CHAT_ID and str(message.from_user.id) != str(ADMIN_CHAT_ID):
        return
    orders = db.recent_orders(5)
    if not orders:
        await message.answer("Заказов пока нет.")
        return
    text = "\n\n".join(
        f"<b>#{o['id']}</b> · {o['total']:,} ₽ · {o['status']}\n{o['contact']}\n{o['items_text']}".replace(",", " ")
        for o in orders
    )
    await message.answer(text, parse_mode="HTML")


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in .env")
    logging.basicConfig(level=logging.INFO)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(Bot(token=BOT_TOKEN))


if __name__ == "__main__":
    asyncio.run(main())
