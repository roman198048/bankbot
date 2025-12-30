"""Обработчики опроса «Мой сценарий»."""
from aiogram import Dispatcher, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from kb import get_main_menu_keyboard


class ScenarioStates(StatesGroup):
    """FSM состояния для опроса."""
    debt_amount = State()
    overdue = State()
    income = State()
    property_status = State()
    urgency = State()


SCENARIO_QUESTIONS = {
    "debt_amount": {
        "question": "1️⃣ <b>Примерная сумма долгов:</b>",
        "options": [
            ("До 300 000 ₽", "debt_300k"),
            ("300 000 — 1 000 000 ₽", "debt_300k_1m"),
            ("1 000 000 — 3 000 000 ₽", "debt_1m_3m"),
            ("Более 3 000 000 ₽", "debt_3m_plus")
        ]
    },
    "overdue": {
        "question": "2️⃣ <b>Есть ли просрочка по платежам:</b>",
        "options": [
            ("Нет просрочки", "overdue_no"),
            ("До 30 дней", "overdue_30"),
            ("30–90 дней", "overdue_30_90"),
            ("Более 90 дней", "overdue_90_plus")
        ]
    },
    "income": {
        "question": "3️⃣ <b>Есть ли официальный доход:</b>",
        "options": [
            ("Да, постоянный", "income_yes"),
            ("Нет", "income_no"),
            ("Частично", "income_partial")
        ]
    },
    "property_status": {
        "question": "4️⃣ <b>Есть ли имущество:</b>",
        "options": [
            ("Нет имущества", "property_none"),
            ("Единственное жилье", "property_house"),
            ("Автомобиль", "property_car"),
            ("Другое имущество", "property_other")
        ]
    },
    "urgency": {
        "question": "5️⃣ <b>Самое срочное:</b>",
        "options": [
            ("Приставы / аресты", "urgency_bailiffs"),
            ("Коллекторы", "urgency_collectors"),
            ("Списания с карты", "urgency_cards"),
            ("Риск потери имущества", "urgency_property"),
            ("Просто хочу понять варианты", "urgency_info")
        ]
    }
}


def get_scenario_keyboard(question_key: str) -> InlineKeyboardMarkup:
    """Получить клавиатуру для вопроса."""
    question_data = SCENARIO_QUESTIONS[question_key]
    buttons = []
    
    for text, value in question_data["options"]:
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"scenario_{question_key}_{value}")])
    
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="scenario_cancel")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


async def start_scenario(callback: CallbackQuery, state: FSMContext):
    """Начать опрос."""
    question_data = SCENARIO_QUESTIONS["debt_amount"]
    text = """<b>🧭 Мой сценарий</b>

Ответьте на 5 коротких вопросов — я предложу варианты действий под вашу ситуацию.

<b>Начинаем:</b>\n\n""" + question_data["question"]
    
    await state.set_state(ScenarioStates.debt_amount)
    await callback.message.edit_text(text, reply_markup=get_scenario_keyboard("debt_amount"))
    await callback.answer()


async def process_debt_amount(callback: CallbackQuery, state: FSMContext):
    """Обработать ответ на вопрос о сумме долга."""
    value = callback.data.replace("scenario_debt_amount_", "")
    await state.update_data(debt_amount=value)
    
    question_data = SCENARIO_QUESTIONS["overdue"]
    text = question_data["question"]
    
    await state.set_state(ScenarioStates.overdue)
    await callback.message.edit_text(text, reply_markup=get_scenario_keyboard("overdue"))
    await callback.answer()


async def process_overdue(callback: CallbackQuery, state: FSMContext):
    """Обработать ответ на вопрос о просрочке."""
    value = callback.data.replace("scenario_overdue_", "")
    await state.update_data(overdue=value)
    
    question_data = SCENARIO_QUESTIONS["income"]
    text = question_data["question"]
    
    await state.set_state(ScenarioStates.income)
    await callback.message.edit_text(text, reply_markup=get_scenario_keyboard("income"))
    await callback.answer()


async def process_income(callback: CallbackQuery, state: FSMContext):
    """Обработать ответ на вопрос о доходе."""
    value = callback.data.replace("scenario_income_", "")
    await state.update_data(income=value)
    
    question_data = SCENARIO_QUESTIONS["property_status"]
    text = question_data["question"]
    
    await state.set_state(ScenarioStates.property_status)
    await callback.message.edit_text(text, reply_markup=get_scenario_keyboard("property_status"))
    await callback.answer()


async def process_property(callback: CallbackQuery, state: FSMContext):
    """Обработать ответ на вопрос об имуществе."""
    value = callback.data.replace("scenario_property_status_", "")
    await state.update_data(property_status=value)
    
    question_data = SCENARIO_QUESTIONS["urgency"]
    text = question_data["question"]
    
    await state.set_state(ScenarioStates.urgency)
    await callback.message.edit_text(text, reply_markup=get_scenario_keyboard("urgency"))
    await callback.answer()


async def process_urgency(callback: CallbackQuery, state: FSMContext):
    """Обработать последний вопрос и показать результаты."""
    value = callback.data.replace("scenario_urgency_", "")
    data = await state.get_data()
    data["urgency"] = value
    await state.clear()
    
    # Генерируем сценарии на основе ответов
    scenarios = generate_scenarios(data)
    
    text = "<b>🎯 Варианты действий под вашу ситуацию:</b>\n\n"
    text += scenarios
    text += "\n\n<b>Ответ носит общий информационный характер и не является юридической консультацией.</b>"
    
    # Сохраняем информацию о том, что заявка пришла из сценария
    await state.update_data(from_scenario=True)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Оставить заявку", callback_data="lead_start"),
            InlineKeyboardButton(text="☎️ Связаться с человеком", callback_data="contact")
        ],
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


def generate_scenarios(data: dict) -> str:
    """Генерация сценариев на основе ответов."""
    debt_amount = data.get("debt_amount", "")
    overdue = data.get("overdue", "")
    income = data.get("income", "")
    property_status = data.get("property_status", "")
    urgency = data.get("urgency", "")
    
    scenarios = []
    
    # Сценарий 1: Банкротство
    if (debt_amount in ["debt_300k_1m", "debt_1m_3m", "debt_3m_plus"] or 
        overdue in ["overdue_90_plus"] or
        urgency in ["urgency_bailiffs", "urgency_property"]):
        scenarios.append("""<b>1. Банкротство физического лица</b>
• Подходит при сумме долгов от 500 000 ₽
• Останавливает действия приставов и коллекторов
• Списание долгов после завершения процедуры
• Требует времени (6–12 месяцев) и затрат""")
    
    # Сценарий 2: Реструктуризация / Мировое соглашение
    if income in ["income_yes", "income_partial"] and overdue in ["overdue_no", "overdue_30"]:
        scenarios.append("""<b>2. Реструктуризация долгов</b>
• Договоренность с кредиторами о новых условиях
• Рассрочка платежей на срок до 3–5 лет
• Сохранение репутации, без процедуры банкротства
• Требует стабильного дохода""")
    
    # Сценарий 3: Защита от приставов / Временные меры
    if urgency in ["urgency_bailiffs", "urgency_collectors", "urgency_cards"]:
        scenarios.append("""<b>3. Защита от взысканий</b>
• Обжалование действий приставов при необходимости
• Переговоры с кредиторами о временной отсрочке
• Рассмотрение вопроса о банкротстве для остановки взысканий
• Важно действовать быстро при угрозах имуществу""")
    
    # Если сценарии не подобраны, даем общие рекомендации
    if not scenarios:
        scenarios.append("""<b>1. Консультация со специалистом</b>
• Рекомендуем получить персональную консультацию
• Ситуация требует индивидуальной оценки
• Возможны варианты без банкротства""")
    
    return "\n\n".join(scenarios)


async def cancel_scenario(callback: CallbackQuery, state: FSMContext):
    """Отменить опрос."""
    await state.clear()
    await callback.message.edit_text("Опрос отменен.")
    await callback.message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())
    await callback.answer()


def register_handlers(dp: Dispatcher):
    """Регистрация handlers."""
    dp.callback_query.register(start_scenario, F.data == "scenario_start")
    dp.callback_query.register(process_debt_amount, ScenarioStates.debt_amount, F.data.startswith("scenario_debt_amount_"))
    dp.callback_query.register(process_overdue, ScenarioStates.overdue, F.data.startswith("scenario_overdue_"))
    dp.callback_query.register(process_income, ScenarioStates.income, F.data.startswith("scenario_income_"))
    dp.callback_query.register(process_property, ScenarioStates.property_status, F.data.startswith("scenario_property_status_"))
    dp.callback_query.register(process_urgency, ScenarioStates.urgency, F.data.startswith("scenario_urgency_"))
    dp.callback_query.register(cancel_scenario, F.data == "scenario_cancel")

