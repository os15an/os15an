from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.test import APIClient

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

    def test_followers_count(self):
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.assertEqual(user.followers_count, 0)

    def test_following_count(self):
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.assertEqual(user.following_count, 0)

    def test_posts_count(self):
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.assertEqual(user.posts_count, 0)


@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_AUTHENTICATION_CLASSES': [
            'rest_framework.authentication.SessionAuthentication',
        ],
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.IsAuthenticatedOrReadOnly',
        ],
    }
)
class UserSerializerTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_success(self):
        resp = self.client.post('/api/users/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'securepass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_duplicate_email(self):
        User.objects.create_user(
            username='existing', email='dup@example.com', password='pass12345',
        )
        resp = self.client.post('/api/users/register/', {
            'username': 'newuser',
            'email': 'dup@example.com',
            'password': 'securepass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_short_password(self):
        resp = self.client.post('/api/users/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'short',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_email(self):
        resp = self.client.post('/api/users/register/', {
            'username': 'newuser',
            'email': '',
            'password': 'securepass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)


@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_AUTHENTICATION_CLASSES': [
            'rest_framework.authentication.SessionAuthentication',
        ],
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.IsAuthenticatedOrReadOnly',
        ],
        'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
        'PAGE_SIZE': 20,
    }
)
class UserViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123',
        )

    def test_login_success(self):
        resp = self.client.post('/api/users/login/', {
            'username': 'testuser',
            'password': 'testpass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['username'], 'testuser')

    def test_login_invalid_credentials(self):
        resp = self.client.post('/api/users/login/', {
            'username': 'testuser',
            'password': 'wrongpassword',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_logout(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/users/logout/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_logout_unauthenticated(self):
        resp = self.client.post('/api/users/logout/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_current_user(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/users/me/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['username'], 'testuser')

    def test_current_user_unauthenticated(self):
        resp = self.client.get('/api/users/me/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_view(self):
        resp = self.client.get('/api/users/testuser/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['username'], 'testuser')

    def test_profile_update_own(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.patch('/api/users/testuser/', {'bio': 'Updated bio'})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.bio, 'Updated bio')

    def test_profile_update_other_user(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.patch('/api/users/otheruser/', {'bio': 'Hacked'})
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_change_password(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/users/change-password/', {
            'old_password': 'testpass123',
            'new_password': 'newsecurepass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newsecurepass123'))

    def test_change_password_wrong_old(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/users/change-password/', {
            'old_password': 'wrongoldpass',
            'new_password': 'newsecurepass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_search(self):
        resp = self.client.get('/api/users/search/?q=test')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['count'], 1)

    def test_user_search_empty_query(self):
        resp = self.client.get('/api/users/search/?q=')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['count'], 0)

    def test_user_search_no_results(self):
        resp = self.client.get('/api/users/search/?q=nonexistent')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['count'], 0)
