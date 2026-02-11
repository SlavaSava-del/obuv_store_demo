import unittest
import psycopg2

from database.connection import get_connection
from src.models import DatabaseManager


class TestUserAuthorizationAutomation(unittest.TestCase):
    TEST_LOGIN = "auto.auth@test.local"
    TEST_PASSWORD = "AutoPass123"
    TEST_FULL_NAME = "Авто Тест Авторизация"
    TEST_ROLE = "client"

    def setUp(self):
        try:
            self.conn = get_connection()
            self.cursor = self.conn.cursor()
        except psycopg2.OperationalError as exc:
            self.skipTest(f"База данных недоступна для автотеста: {exc}")

        # Подготовка тестового пользователя
        self.cursor.execute("DELETE FROM users WHERE login = %s", (self.TEST_LOGIN,))
        self.cursor.execute(
            """
            INSERT INTO users (role, full_name, login, password)
            VALUES (%s, %s, %s, %s)
            """,
            (self.TEST_ROLE, self.TEST_FULL_NAME, self.TEST_LOGIN, self.TEST_PASSWORD),
        )
        self.conn.commit()

    def tearDown(self):
        if hasattr(self, "cursor") and self.cursor:
            self.cursor.execute("DELETE FROM users WHERE login = %s", (self.TEST_LOGIN,))
            self.conn.commit()
            self.cursor.close()

        if hasattr(self, "conn") and self.conn:
            self.conn.close()

    def test_1_auth_positive(self):
        """Позитивный тест: корректный логин и пароль."""
        user = DatabaseManager.authenticate(self.TEST_LOGIN, self.TEST_PASSWORD)

        self.assertIsNotNone(user, "Пользователь не авторизовался с корректными данными")
        self.assertEqual(user.login, self.TEST_LOGIN, "Логин авторизованного пользователя не совпадает")
        self.assertEqual(user.full_name, self.TEST_FULL_NAME, "ФИО авторизованного пользователя не совпадает")
        self.assertEqual(user.role, self.TEST_ROLE, "Роль авторизованного пользователя не совпадает")

    def test_2_auth_negative_wrong_password(self):
        """Негативный тест: корректный логин, но неверный пароль."""
        user = DatabaseManager.authenticate(self.TEST_LOGIN, "WrongPassword")

        self.assertIsNone(user, "Авторизация не должна проходить с неверным паролем")


if __name__ == "__main__":
    unittest.main()
