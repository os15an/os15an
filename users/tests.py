from django.test import TestCase

from .models import User


class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
        )
        self.assertEqual(user.username, 'testuser')
        self.assertTrue(user.check_password('testpass123'))

    def test_user_str(self):
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.assertEqual(str(user), 'testuser')

    def test_user_defaults(self):
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.assertEqual(user.bio, '')
        self.assertFalse(user.is_private)
        self.assertEqual(user.website, '')
