from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from followers.models import Follow
from users.models import User

from .models import Post


def create_test_image():
    img = Image.new('RGB', (100, 100), color='red')
    buf = BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return SimpleUploadedFile('test.jpg', buf.read(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT='/tmp/test_media/')
class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123',
        )
        self.post = Post.objects.create(
            author=self.user,
            caption='Test caption',
            image=create_test_image(),
        )

    def test_post_str(self):
        self.assertIn('testuser', str(self.post))

    def test_post_likes_count(self):
        self.assertEqual(self.post.likes_count, 0)

    def test_post_comments_count(self):
        self.assertEqual(self.post.comments_count, 0)

    def test_post_ordering(self):
        post2 = Post.objects.create(
            author=self.user,
            caption='Second post',
            image=create_test_image(),
        )
        posts = list(Post.objects.all())
        self.assertEqual(posts[0], post2)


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
class PostViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser', password='testpass123',
        )
        self.other_user = User.objects.create_user(
            username='otheruser', password='otherpass123',
        )
        self.post = Post.objects.create(
            author=self.user,
            caption='Test post',
            image=create_test_image(),
        )

    def test_list_posts(self):
        resp = self.client.get('/api/posts/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_create_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/posts/create/', {
            'caption': 'New post',
            'image': create_test_image(),
        }, format='multipart')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_create_post_unauthenticated(self):
        resp = self.client.post('/api/posts/create/', {
            'caption': 'New post',
            'image': create_test_image(),
        }, format='multipart')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_post_detail(self):
        resp = self.client.get(f'/api/posts/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['caption'], 'Test post')

    def test_delete_own_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.delete(f'/api/posts/{self.post.pk}/delete/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_delete_other_user_post(self):
        self.client.force_authenticate(user=self.other_user)
        resp = self.client.delete(f'/api/posts/{self.post.pk}/delete/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_nonexistent_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.delete('/api/posts/99999/delete/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_posts(self):
        resp = self.client.get('/api/posts/user/testuser/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_feed_authenticated(self):
        Follow.objects.create(follower=self.user, following=self.other_user)
        Post.objects.create(
            author=self.other_user,
            caption='Other user post',
            image=create_test_image(),
        )
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/posts/feed/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_feed_unauthenticated(self):
        resp = self.client.get('/api/posts/feed/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_post_is_liked_field(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get(f'/api/posts/{self.post.pk}/')
        self.assertFalse(resp.data['is_liked'])
