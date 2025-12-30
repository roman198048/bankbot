"""Инициализация handlers."""
from aiogram import Dispatcher

from . import menu, faq, leads, scenario, check, admin


def setup_handlers(dp: Dispatcher):
    """Регистрация всех handlers."""
    menu.register_handlers(dp)
    faq.register_handlers(dp)
    leads.register_handlers(dp)
    scenario.register_handlers(dp)
    check.register_handlers(dp)
    admin.register_handlers(dp)

