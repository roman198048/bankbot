"""Обработчики формы лида."""
from aiogram import Dispatcher, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

from services.storage import get_storage
from utils.validators import validate_phone, validate_name, validate_city
from utils.notifications import notify_manager
from kb import get_main_menu_keyboard, get_cancel_keyboard


class LeadForm(StatesGroup):
    """FSM состояния для формы лида."""
    name = State()
    city = State()
    phone = State()


async def start_lead_form(callback: CallbackQuery, state: FSMContext):
    """Начать форму лида."""
    # Определяем источник
    source = "menu"
    if callback.data == "lead_start":
        # Проверяем, откуда пришла заявка по предыдущему состоянию
        data = await state.get_data()
        if data.get("from_scenario"):
            source = "scenario"
        elif data.get("from_faq"):
            source = "faq"
        elif data.get("from_check"):
            source = "check"
    await state.update_data(source=source)
    
    # Проверяем, может ли пользователь подать заявку
    storage = get_storage()
    can_submit, last_submission = await storage.can_submit_lead(callback.from_user.id)
    
    if not can_submit:
        from datetime import datetime, timedelta
        if last_submission:
            time_diff = datetime.utcnow() - last_submission
            hours_left = int((timedelta(hours=24) - time_diff).total_seconds() / 3600)
        else:
            hours_left = 24
        text = f"""⏳ Вы уже подавали заявку недавно. 

Повторная заявка возможна через 24 часа после предыдущей.

Для срочных вопросов используйте кнопку "☎️ Связаться с человеком"."""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="☎️ Связаться с человеком", callback_data="contact")],
            [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")]
        ])
        await callback.message.edit_text(text, reply_markup=keyboard)
        await callback.answer()
        return
    
    text = """<b>👤 Оставить заявку</b>

Заполните форму. Все поля обязательны.

<b>Шаг 1/3:</b> Введите ваше имя:"""
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    
    await state.set_state(LeadForm.name)
    await callback.message.edit_text(text)
    await callback.message.answer("Введите ваше имя:", reply_markup=keyboard)
    await callback.answer()


async def process_name(message: Message, state: FSMContext):
    """Обработать имя."""
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=ReplyKeyboardRemove())
        await message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())
        return
    
    is_valid, result = validate_name(message.text)
    if not is_valid:
        await message.answer(f"❌ {result}\n\nПожалуйста, введите корректное имя:")
        return
    
    await state.update_data(name=result)
    await state.set_state(LeadForm.city)
    
    await message.answer(
        f"✅ Имя: {result}\n\n<b>Шаг 2/3:</b> Введите ваш город:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True
        )
    )


async def process_city(message: Message, state: FSMContext):
    """Обработать город."""
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=ReplyKeyboardRemove())
        await message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())
        return
    
    is_valid, result = validate_city(message.text)
    if not is_valid:
        await message.answer(f"❌ {result}\n\nПожалуйста, введите корректное название города:")
        return
    
    await state.update_data(city=result)
    await state.set_state(LeadForm.phone)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Отправить номер", request_contact=True)],
            [KeyboardButton(text="❌ Отмена")]
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        f"✅ Город: {result}\n\n<b>Шаг 3/3:</b> Введите ваш телефон:\n\n"
        f"Формат: +7XXXXXXXXXX или 8XXXXXXXXXX\n"
        f"Или нажмите кнопку «Отправить номер»",
        reply_markup=keyboard
    )


async def process_phone(message: Message, state: FSMContext):
    """Обработать телефон."""
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=ReplyKeyboardRemove())
        await message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())
        return
    
    phone = message.text.strip()
    is_valid, normalized_phone = validate_phone(phone)
    
    if not is_valid:
        await message.answer(
            "❌ Неверный формат телефона.\n\n"
            "Введите телефон в формате: +7XXXXXXXXXX или 8XXXXXXXXXX\n"
            "Или нажмите кнопку «Отправить номер»"
        )
        return
    
    data = await state.get_data()
    await state.clear()
    
    # Определяем источник
    source = data.get("source", "menu")
    
    # Сохраняем лид
    storage = get_storage()
    lead = await storage.save_lead(
        telegram_user_id=message.from_user.id,
        username=message.from_user.username,
        name=data["name"],
        city=data["city"],
        phone=normalized_phone,
        source=source
    )
    
    # Отправляем уведомление менеджеру
    await notify_manager(
        message.bot,
        message.from_user.id,
        message.from_user.username,
        data["name"],
        data["city"],
        normalized_phone,
        source
    )
    
    text = f"""✅ <b>Заявка успешно отправлена!</b>

<b>Имя:</b> {data['name']}
<b>Город:</b> {data['city']}
<b>Телефон:</b> {normalized_phone}

Наш менеджер свяжется с вами в ближайшее время."""
    
    await message.answer(text, reply_markup=ReplyKeyboardRemove())
    await message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())


async def process_contact(message: Message, state: FSMContext):
    """Обработать отправленный контакт."""
    if not message.contact:
        return
    
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    
    is_valid, normalized_phone = validate_phone(phone)
    
    if not is_valid:
        await message.answer(
            "❌ Не удалось обработать номер телефона.\n\n"
            "Попробуйте ввести номер вручную."
        )
        return
    
    data = await state.get_data()
    await state.clear()
    
    source = data.get("source", "menu")
    
    storage = get_storage()
    lead = await storage.save_lead(
        telegram_user_id=message.from_user.id,
        username=message.from_user.username,
        name=data["name"],
        city=data["city"],
        phone=normalized_phone,
        source=source
    )
    
    await notify_manager(
        message.bot,
        message.from_user.id,
        message.from_user.username,
        data["name"],
        data["city"],
        normalized_phone,
        source
    )
    
    text = f"""✅ <b>Заявка успешно отправлена!</b>

<b>Имя:</b> {data['name']}
<b>Город:</b> {data['city']}
<b>Телефон:</b> {normalized_phone}

Наш менеджер свяжется с вами в ближайшее время."""
    
    await message.answer(text, reply_markup=ReplyKeyboardRemove())
    await message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())


async def handle_cancel(callback: CallbackQuery, state: FSMContext):
    """Обработать отмену."""
    await state.clear()
    await callback.message.edit_text("Отменено.")
    await callback.message.answer("Выберите действие:", reply_markup=get_main_menu_keyboard())
    await callback.answer()


async def show_contact(callback: CallbackQuery):
    """Показать контактную информацию."""
    text = """<b>☎️ Связаться с человеком</b>

Для связи с нашим специалистом:
• Оставьте заявку через кнопку «👤 Оставить заявку»
• Мы свяжемся с вами в рабочее время

Если ситуация срочная — укажите это в заявке."""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Оставить заявку", callback_data="lead_start")],
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


def register_handlers(dp: Dispatcher):
    """Регистрация handlers."""
    dp.callback_query.register(start_lead_form, F.data == "lead_start")
    dp.callback_query.register(handle_cancel, F.data == "cancel")
    dp.callback_query.register(show_contact, F.data == "contact")
    dp.message.register(process_name, LeadForm.name)
    dp.message.register(process_city, LeadForm.city)
    dp.message.register(process_phone, LeadForm.phone)
    dp.message.register(process_contact, LeadForm.phone, F.contact)

