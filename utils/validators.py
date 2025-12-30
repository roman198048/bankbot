"""Валидаторы данных."""
import re


def validate_phone(phone: str) -> tuple[bool, str]:
    """Валидация и нормализация телефона."""
    # Убираем все пробелы, дефисы и скобки
    phone_clean = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Проверяем форматы: +7XXXXXXXXXX или 8XXXXXXXXXX
    pattern_8 = r'^8\d{10}$'
    pattern_7 = r'^\+7\d{10}$'
    pattern_7_no_plus = r'^7\d{10}$'
    
    if re.match(pattern_8, phone_clean):
        # Преобразуем 8 в +7
        normalized = '+7' + phone_clean[1:]
        return True, normalized
    elif re.match(pattern_7, phone_clean):
        return True, phone_clean
    elif re.match(pattern_7_no_plus, phone_clean):
        normalized = '+' + phone_clean
        return True, normalized
    
    return False, phone


def validate_name(name: str) -> tuple[bool, str]:
    """Валидация имени."""
    name = name.strip()
    if len(name) < 2:
        return False, "Имя слишком короткое"
    if len(name) > 100:
        return False, "Имя слишком длинное"
    if not re.match(r'^[а-яА-ЯёЁa-zA-Z\s\-]+$', name):
        return False, "Имя содержит недопустимые символы"
    return True, name


def validate_city(city: str) -> tuple[bool, str]:
    """Валидация города."""
    city = city.strip()
    if len(city) < 2:
        return False, "Название города слишком короткое"
    if len(city) > 100:
        return False, "Название города слишком длинное"
    return True, city

