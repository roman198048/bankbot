"""Обработчики главного меню."""
from aiogram import Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from kb import get_main_menu_keyboard


async def cmd_start(message: Message):
    """Обработчик команды /start."""
    text = """<b>Добро пожаловать в бот Федерального центра банкротств</b>

Я помогу вам:
• Получить ответы на вопросы о банкротстве
• Пройти быстрый сценарий под вашу ситуацию
• Оставить заявку на консультацию

Выберите действие:"""
    
    await message.answer(text, reply_markup=get_main_menu_keyboard())


async def cmd_help(message: Message):
    """Обработчик команды /help."""
    text = """<b>Помощь</b>

Доступные функции:
• <b>📚 Вопросы про банкротство</b> — база знаний с ответами
• <b>🧭 Мой сценарий</b> — быстрый опрос для подбора вариантов
• <b>✅ Проверить подхожу ли я</b> — чек-лист критериев
• <b>👤 Оставить заявку</b> — отправить заявку менеджеру
• <b>☎️ Связаться с человеком</b> — контактная информация

Используйте кнопки меню для навигации."""
    
    await message.answer(text)


async def cmd_menu(message: Message):
    """Обработчик команды /menu — вернуться в главное меню."""
    text = "Выберите действие:"
    await message.answer(text, reply_markup=get_main_menu_keyboard())


async def callback_main_menu(callback: CallbackQuery):
    """Обработчик возврата в главное меню."""
    text = "Выберите действие:"
    await callback.message.edit_text(text, reply_markup=get_main_menu_keyboard())
    await callback.answer()


def register_handlers(dp: Dispatcher):
    """Регистрация handlers."""
    dp.message.register(cmd_start, CommandStart())
    dp.message.register(cmd_help, Command("help"))
    dp.message.register(cmd_menu, Command("menu"))
    dp.callback_query.register(callback_main_menu, F.data == "main_menu")

