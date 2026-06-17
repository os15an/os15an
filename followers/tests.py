from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.test import APIClient

from users.models import User

from .models import Follow


class FollowModelTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1', password='pass12345',
        )
        self.user2 = User.objects.create_user(
            username='user2', password='pass12345',
        )

    def test_follow_str(self):
        follow = Follow.objects.create(follower=self.user1, following=self.user2)
        self.assertIn('user1', str(follow))
        self.assertIn('user2', str(follow))

    def test_self_follow_clean_validation(self):
        follow = Follow(follower=self.user1, following=self.user1)
        with self.assertRaises(ValidationError):
            follow.clean()

    def test_unique_follow_constraint(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        with self.assertRaises(Exception):
            Follow.objects.create(follower=self.user1, following=self.user2)

    def test_followers_count_on_user(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        self.assertEqual(self.user2.followers_count, 1)
        self.assertEqual(self.user1.followers_count, 0)

    def test_following_count_on_user(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        self.assertEqual(self.user1.following_count, 1)
        self.assertEqual(self.user2.following_count, 0)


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
class FollowViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            username='user1', password='pass12345',
        )
        self.user2 = User.objects.create_user(
            username='user2', password='pass12345',
        )
        self.user3 = User.objects.create_user(
            username='user3', password='pass12345',
        )

    def test_follow_user(self):
        self.client.force_authenticate(user=self.user1)
        resp = self.client.post('/api/followers/toggle/user2/')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(resp.data['following'])
        self.assertTrue(
            Follow.objects.filter(
                follower=self.user1, following=self.user2,
            ).exists(),
        )

    def test_unfollow_user(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        self.client.force_authenticate(user=self.user1)
        resp = self.client.post('/api/followers/toggle/user2/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertFalse(resp.data['following'])
        self.assertFalse(
            Follow.objects.filter(
                follower=self.user1, following=self.user2,
            ).exists(),
        )

    def test_follow_self(self):
        self.client.force_authenticate(user=self.user1)
        resp = self.client.post('/api/followers/toggle/user1/')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_follow_nonexistent_user(self):
        self.client.force_authenticate(user=self.user1)
        resp = self.client.post('/api/followers/toggle/nonexistent/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_follow_unauthenticated(self):
        resp = self.client.post('/api/followers/toggle/user2/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_followers_list(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        Follow.objects.create(follower=self.user3, following=self.user2)
        resp = self.client.get('/api/followers/user2/followers/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 2)

    def test_followers_list_empty(self):
        resp = self.client.get('/api/followers/user1/followers/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 0)

    def test_followers_list_nonexistent_user(self):
        resp = self.client.get('/api/followers/nonexistent/followers/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_following_list(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        Follow.objects.create(follower=self.user1, following=self.user3)
        resp = self.client.get('/api/followers/user1/following/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 2)

    def test_following_list_nonexistent_user(self):
        resp = self.client.get('/api/followers/nonexistent/following/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_is_following_true(self):
        Follow.objects.create(follower=self.user1, following=self.user2)
        self.client.force_authenticate(user=self.user1)
        resp = self.client.get('/api/followers/user2/is-following/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['is_following'])

    def test_is_following_false(self):
        self.client.force_authenticate(user=self.user1)
        resp = self.client.get('/api/followers/user2/is-following/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertFalse(resp.data['is_following'])

    def test_is_following_unauthenticated(self):
        resp = self.client.get('/api/followers/user2/is-following/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)
