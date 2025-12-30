"""Клавиатуры бота."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Вопросы про банкротство", callback_data="faq_topics")],
        [InlineKeyboardButton(text="🧭 Мой сценарий (за 1 минуту)", callback_data="scenario_start")],
        [InlineKeyboardButton(text="✅ Проверить подхожу ли я", callback_data="check_start")],
        [InlineKeyboardButton(text="👤 Оставить заявку", callback_data="lead_start")],
        [InlineKeyboardButton(text="☎️ Связаться с человеком", callback_data="contact")],
    ])


def get_back_keyboard(callback_data: str = "main_menu") -> InlineKeyboardMarkup:
    """Кнопка «Назад»."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=callback_data)]
    ])


def get_faq_actions_keyboard() -> InlineKeyboardMarkup:
    """Кнопки действий после показа FAQ."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧭 Мой сценарий", callback_data="scenario_start"),
            InlineKeyboardButton(text="👤 Оставить заявку", callback_data="lead_start")
        ],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="main_menu")]
    ])


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Кнопка «Отмена»."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]
    ])

