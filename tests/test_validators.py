"""Тесты для валидаторов."""
import unittest
from utils.validators import validate_phone, validate_name, validate_city


class TestValidators(unittest.TestCase):
    """Тесты валидации данных."""
    
    def test_validate_phone_8_format(self):
        """Тест валидации телефона с форматом 8XXXXXXXXXX."""
        is_valid, normalized = validate_phone("89161234567")
        self.assertTrue(is_valid)
        self.assertEqual(normalized, "+79161234567")
    
    def test_validate_phone_7_format(self):
        """Тест валидации телефона с форматом +7XXXXXXXXXX."""
        is_valid, normalized = validate_phone("+79161234567")
        self.assertTrue(is_valid)
        self.assertEqual(normalized, "+79161234567")
    
    def test_validate_phone_7_no_plus(self):
        """Тест валидации телефона с форматом 7XXXXXXXXXX."""
        is_valid, normalized = validate_phone("79161234567")
        self.assertTrue(is_valid)
        self.assertEqual(normalized, "+79161234567")
    
    def test_validate_phone_with_spaces(self):
        """Тест валидации телефона с пробелами."""
        is_valid, normalized = validate_phone("8 (916) 123-45-67")
        self.assertTrue(is_valid)
        self.assertEqual(normalized, "+79161234567")
    
    def test_validate_phone_invalid(self):
        """Тест невалидного телефона."""
        is_valid, normalized = validate_phone("12345")
        self.assertFalse(is_valid)
    
    def test_validate_name_valid(self):
        """Тест валидного имени."""
        is_valid, result = validate_name("Иван Иванов")
        self.assertTrue(is_valid)
        self.assertEqual(result, "Иван Иванов")
    
    def test_validate_name_too_short(self):
        """Тест слишком короткого имени."""
        is_valid, result = validate_name("И")
        self.assertFalse(is_valid)
    
    def test_validate_name_invalid_chars(self):
        """Тест имени с недопустимыми символами."""
        is_valid, result = validate_name("Иван123")
        self.assertFalse(is_valid)
    
    def test_validate_city_valid(self):
        """Тест валидного города."""
        is_valid, result = validate_city("Москва")
        self.assertTrue(is_valid)
        self.assertEqual(result, "Москва")
    
    def test_validate_city_too_short(self):
        """Тест слишком короткого названия города."""
        is_valid, result = validate_city("М")
        self.assertFalse(is_valid)


if __name__ == "__main__":
    unittest.main()

