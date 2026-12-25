"""Karkas Telegram Bot Template — production-ready aiogram 3 starter."""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")

router = Router()


class LeadForm(StatesGroup):
    name = State()
    task = State()
    contact = State()


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚀 Оставить заявку")],
            [KeyboardButton(text="💰 Услуги и цены"), KeyboardButton(text="📞 Контакты")],
        ],
        resize_keyboard=True,
    )


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Это бот-шаблон от Karkas.\n"
        "Выберите действие на клавиатуре ниже 👇",
        reply_markup=main_keyboard(),
    )


@router.message(F.text == "💰 Услуги и цены")
async def show_prices(message: Message) -> None:
    await message.answer(
        "• Сайты и лендинги — от 30 000 ₽\n"
        "• Веб-приложения и CRM — от 60 000 ₽\n"
        "• Telegram-боты — от 20 000 ₽\n"
        "• AI-ассистенты (LLM/RAG) — от 30 000 ₽\n"
        "• Backend и API — от 40 000 ₽"
    )


@router.message(F.text == "📞 Контакты")
async def show_contacts(message: Message) -> None:
    await message.answer("Сайт: https://karkas-dev.github.io\nTelegram: @ne_dosyp")


@router.message(F.text == "🚀 Оставить заявку")
async def start_lead(message: Message, state: FSMContext) -> None:
    await state.set_state(LeadForm.name)
    await message.answer("Как вас зовут?")


@router.message(LeadForm.name)
async def lead_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text)
    await state.set_state(LeadForm.task)
    await message.answer("Коротко опишите задачу:")


@router.message(LeadForm.task)
async def lead_task(message: Message, state: FSMContext) -> None:
    await state.update_data(task=message.text)
    await state.set_state(LeadForm.contact)
    await message.answer("Оставьте контакт для связи (Telegram / телефон):")


@router.message(LeadForm.contact)
async def lead_contact(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    summary = (
        f"🆕 Новая заявка\n"
        f"Имя: {data.get('name')}\n"
        f"Задача: {data.get('task')}\n"
        f"Контакт: {message.text}"
    )
    if ADMIN_CHAT_ID:
        await bot.send_message(int(ADMIN_CHAT_ID), summary)
    await message.answer("Спасибо! Заявка отправлена, скоро свяжемся.", reply_markup=main_keyboard())


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in .env")
    logging.basicConfig(level=logging.INFO)
    dp = Dispatcher()
    dp.include_router(router)
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
