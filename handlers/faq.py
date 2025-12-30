"""Обработчики FAQ."""
from aiogram import Dispatcher, F
from aiogram.types import CallbackQuery

from utils.loader import get_all_questions_formatted
from kb import get_faq_actions_keyboard, get_main_menu_keyboard


def split_questions_into_chunks(questions: list, max_chars: int = 4000) -> list:
    """Разбить список вопросов на части для отправки (по количеству символов)."""
    chunks = []
    current_chunk = []
    current_length = 0
    
    # Первый чанк будет с заголовком, остальные без
    header = "<b>📚 Вопросы про банкротство</b>\n\n"
    header_len = len(header)
    is_first_chunk = True
    
    for question in questions:
        question_line = question + "\n"
        question_len = len(question_line)
        
        # Учитываем заголовок только для первого чанка
        overhead = header_len if is_first_chunk and not current_chunk else 0
        
        # Если добавление этого вопроса превысит лимит, сохраняем текущий чанк
        if current_length + question_len + overhead > max_chars and current_chunk:
            chunks.append(current_chunk)
            current_chunk = [question]
            current_length = question_len
            is_first_chunk = False
        else:
            current_chunk.append(question)
            current_length += question_len
    
    # Добавляем последний чанк
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks


async def show_faq_questions(callback: CallbackQuery):
    """Показать список всех FAQ вопросов."""
    questions = get_all_questions_formatted()
    
    if not questions:
        await callback.message.edit_text(
            "❌ Вопросы не найдены. Обратитесь к администратору.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    chunks = split_questions_into_chunks(questions, max_chars=4000)
    keyboard = get_faq_actions_keyboard()
    
    # Отправляем первый блок (редактируем существующее сообщение)
    header = "<b>📚 Вопросы про банкротство</b>\n\n"
    first_text = header + "\n".join(chunks[0])
    
    if len(chunks) > 1:
        first_text += f"\n\n<i>Показано {len(chunks[0])} из {len(questions)} вопросов. Смотрите следующее сообщение...</i>"
    
    await callback.message.edit_text(first_text, reply_markup=keyboard if len(chunks) == 1 else None)
    
    # Отправляем остальные блоки как новые сообщения
    for i, chunk in enumerate(chunks[1:], start=1):
        chunk_text = "\n".join(chunk)
        
        # Для последнего блока добавляем кнопки
        if i == len(chunks) - 1:
            await callback.message.answer(chunk_text, reply_markup=keyboard)
        else:
            chunk_text += f"\n\n<i>Продолжение ({len(chunk)} вопросов)...</i>"
            await callback.message.answer(chunk_text)
    
    await callback.answer()


def register_handlers(dp: Dispatcher):
    """Регистрация handlers."""
    dp.callback_query.register(show_faq_questions, F.data == "faq_topics")
