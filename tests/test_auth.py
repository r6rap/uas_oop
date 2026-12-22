import unittest
from unittest.mock import patch

from models.user import User
from services.auth_service import AuthService


class TestAuthService(unittest.TestCase):
    def setUp(self):
        self.auth = AuthService()

    def test_register_success(self):
        user = self.auth.register("budi", "budi@mail.com", "1234", "0812")
        self.assertEqual(user.username, "budi")
        self.assertEqual(user.email, "budi@mail.com")

    def test_register_duplicate_email(self):
        self.auth.register("budi", "budi@mail.com", "1234", "0812")
        with self.assertRaises(ValueError):
            self.auth.register("budi2", "budi@mail.com", "abcd", "0813")

    def test_login_success(self):
        self.auth.register("budi", "budi@mail.com", "1234", "0812")
        user = self.auth.login("budi@mail.com", "1234")
        self.assertIsNotNone(user)
        self.assertEqual(user.username, "budi")

    def test_login_wrong_password(self):
        self.auth.register("budi", "budi@mail.com", "1234", "0812")
        user = self.auth.login("budi@mail.com", "salah")
        self.assertIsNone(user)

    def test_login_wrong_email(self):
        self.auth.register("budi", "budi@mail.com", "1234", "0812")
        user = self.auth.login("salah@mail.com", "1234")
        self.assertIsNone(user)

class TestUser(unittest.TestCase):
    @patch("models.user.input_password", lambda x: x)
    def test_change_password_success(self):
        user = User(1, "budi", "budi@mail.com", "abcd1234@", "0812")
        user.change_password("budi@mail.com", "abcd1234@")
        self.assertEqual(user._User__password, "abcd1234@")

    @patch("models.user.input_password", lambda x: x)
    def test_change_password_wrong_email(self):
        user = User(1, "budi", "budi@mail.com", "abcd1234@", "0812")
        with self.assertRaises(ValueError):
            user.change_password("salah@mail.com", "abcd1234@")

if __name__ == "__main__":
    unittest.main()
