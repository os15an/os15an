from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post
from users.models import User

from .models import Comment


def create_test_image():
    img = Image.new('RGB', (100, 100), color='red')
    buf = BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return SimpleUploadedFile('test.jpg', buf.read(), content_type='image/jpeg')


class CommentModelTest(TestCase):
    @override_settings(MEDIA_ROOT='/tmp/test_media/')
    def test_comment_str(self):
        user = User.objects.create_user(username='testuser', password='pass12345')
        post = Post.objects.create(
            author=user, caption='Test', image=create_test_image(),
        )
        comment = Comment.objects.create(
            post=post, author=user, text='Nice photo!',
        )
        self.assertIn('testuser', str(comment))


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
class CommentViewTest(TestCase):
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

    def test_list_comments(self):
        Comment.objects.create(
            post=self.post, author=self.user, text='Comment 1',
        )
        resp = self.client.get(f'/api/comments/post/{self.post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_create_comment(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(
            f'/api/comments/post/{self.post.pk}/create/',
            {'text': 'Great photo!'},
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1)

    def test_create_comment_on_nonexistent_post(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(
            '/api/comments/post/99999/create/',
            {'text': 'Great photo!'},
        )
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_comment_unauthenticated(self):
        resp = self.client.post(
            f'/api/comments/post/{self.post.pk}/create/',
            {'text': 'Great photo!'},
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_comment_empty_text(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(
            f'/api/comments/post/{self.post.pk}/create/',
            {'text': '   '},
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_own_comment(self):
        comment = Comment.objects.create(
            post=self.post, author=self.user, text='Delete me',
        )
        self.client.force_authenticate(user=self.user)
        resp = self.client.delete(f'/api/comments/{comment.pk}/delete/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_other_users_comment(self):
        comment = Comment.objects.create(
            post=self.post, author=self.other_user, text='Not yours',
        )
        self.client.force_authenticate(user=self.user)
        resp = self.client.delete(f'/api/comments/{comment.pk}/delete/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_nonexistent_comment(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.delete('/api/comments/99999/delete/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)
