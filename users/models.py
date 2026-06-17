from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    bio = models.TextField(max_length=500, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    website = models.URLField(max_length=200, blank=True)
    is_private = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    @property
    def followers_count(self):
        return self.followers_received.count()

    @property
    def following_count(self):
        return self.follows_made.count()

    @property
    def posts_count(self):
        return self.posts.count()
