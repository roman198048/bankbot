"""Обработчики чек-листа «Проверить подхожу ли я»."""
from aiogram import Dispatcher, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from kb import get_main_menu_keyboard


CHECKLIST_ITEMS = [
    "Сумма долгов составляет не менее 500 000 рублей",
    "Просрочка платежей составляет не менее 3 месяцев",
    "Невозможность полностью погасить все долги",
    "Отсутствие реальной возможности восстановить платежеспособность",
    "Есть имущество или доход, который можно использовать",
    "Действия приставов или коллекторов создают проблемы",
    "Хотите законно освободиться от долгов"
]


async def show_checklist(callback: CallbackQuery, state: FSMContext):
    """Показать чек-лист."""
    await state.update_data(from_check=True)
    
    checklist_text = "<b>✅ Проверить подхожу ли я</b>\n\n"
    checklist_text += "Отметьте пункты, которые к вам относятся:\n\n"
    
    for i, item in enumerate(CHECKLIST_ITEMS, 1):
        checklist_text += f"{i}. {item}\n"
    
    checklist_text += "\n<b>Если большинство пунктов подходят — вероятно, банкротство для вас возможно.</b>\n\n"
    checklist_text += "Рекомендуем пройти быстрый опрос или оставить заявку для персональной консультации."
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧭 Пройти сценарий", callback_data="scenario_start"),
            InlineKeyboardButton(text="👤 Оставить заявку", callback_data="lead_start")
        ],
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(checklist_text, reply_markup=keyboard)
    await callback.answer()


def register_handlers(dp: Dispatcher):
    """Регистрация handlers."""
    dp.callback_query.register(show_checklist, F.data == "check_start")

