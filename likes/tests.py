from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post
from users.models import User

from .models import Like


def create_test_image():
    img = Image.new('RGB', (100, 100), color='red')
    buf = BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return SimpleUploadedFile('test.jpg', buf.read(), content_type='image/jpeg')


class LikeModelTest(TestCase):
    @override_settings(MEDIA_ROOT='/tmp/test_media/')
    def test_like_str(self):
        user = User.objects.create_user(username='testuser', password='pass12345')
        post = Post.objects.create(
            author=user, caption='Test', image=create_test_image(),
        )
        like = Like.objects.create(user=user, post=post)
        self.assertIn('testuser', str(like))


@override_settings(
    MEDIA_ROOT='/tmp/test_media/',
    REST_FRAMEWORK={
        'DEFAULT_AUTHENTICATION_CLASSES': [
            'rest_framework.authentication.SessionAuthentication',
        ],
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.IsAuthenticatedOrReadOnly',
        ],
    },
)
class LikeViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser', password='testpass123',
        )
        self.post = Post.objects.create(
            author=self.user,
            caption='Test post',
            image=create_test_image(),
        )

    def test_like_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(f'/api/likes/toggle/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(resp.data['liked'])
        self.assertEqual(Like.objects.count(), 1)

    def test_unlike_post(self):
        Like.objects.create(user=self.user, post=self.post)
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(f'/api/likes/toggle/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertFalse(resp.data['liked'])
        self.assertEqual(Like.objects.count(), 0)

    def test_like_nonexistent_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/likes/toggle/99999/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_like_unauthenticated(self):
        resp = self.client.post(f'/api/likes/toggle/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_post_likes(self):
        Like.objects.create(user=self.user, post=self.post)
        resp = self.client.get(f'/api/likes/post/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)

    def test_list_likes_empty(self):
        resp = self.client.get(f'/api/likes/post/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 0)

    def test_unique_like_constraint(self):
        Like.objects.create(user=self.user, post=self.post)
        with self.assertRaises(Exception):
            Like.objects.create(user=self.user, post=self.post)
