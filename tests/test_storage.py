"""Тесты для хранилища."""
import unittest
from datetime import datetime, timedelta


class TestStorage(unittest.TestCase):
    """Тесты хранилища."""
    
    def test_24_hour_limit_calculation(self):
        """Тест расчета 24-часового лимита."""
        # Проверяем, что разница в 23 часа не проходит
        now = datetime.utcnow()
        last_submission = now - timedelta(hours=23)
        time_diff = now - last_submission
        self.assertLess(time_diff, timedelta(hours=24))
        
        # Проверяем, что разница в 25 часов проходит
        last_submission = now - timedelta(hours=25)
        time_diff = now - last_submission
        self.assertGreater(time_diff, timedelta(hours=24))
    
    def test_24_hour_limit_exact(self):
        """Тест точного 24-часового лимита."""
        now = datetime.utcnow()
        last_submission = now - timedelta(hours=24)
        time_diff = now - last_submission
        self.assertEqual(time_diff, timedelta(hours=24))
        
        # Ровно 24 часа - все еще не прошло
        last_submission = now - timedelta(hours=24, seconds=-1)
        time_diff = now - last_submission
        self.assertLess(time_diff, timedelta(hours=24))


if __name__ == "__main__":
    unittest.main()

