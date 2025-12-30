"""Загрузка FAQ вопросов."""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Глобальная переменная для хранения FAQ
_faq_data = None


def load_faq_questions():
    """Загрузить FAQ вопросы из JSON файла."""
    global _faq_data
    
    faq_path = Path(__file__).parent.parent / "kb" / "faq_questions_ru.json"
    
    if not faq_path.exists():
        raise FileNotFoundError(f"FAQ file not found: {faq_path}")
    
    try:
        with open(faq_path, "r", encoding="utf-8") as f:
            _faq_data = json.load(f)
        logger.info(f"FAQ loaded: {len(_faq_data.get('categories', []))} categories")
        return _faq_data
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing FAQ JSON: {e}")
        raise
    except Exception as e:
        logger.error(f"Error loading FAQ: {e}")
        raise


def get_faq_questions():
    """Получить загруженные FAQ вопросы."""
    if _faq_data is None:
        load_faq_questions()
    return _faq_data


def reload_faq_questions():
    """Перезагрузить FAQ вопросы (для админа)."""
    global _faq_data
    _faq_data = None
    return load_faq_questions()


def get_all_questions_formatted() -> list:
    """Получить все вопросы в формате 'Категория — Вопрос'."""
    faq = get_faq_questions()
    questions_list = []
    
    for category in faq.get("categories", []):
        category_name = category.get("name", "")
        for question in category.get("questions", []):
            questions_list.append(f"{category_name} — {question}")
    
    return questions_list

