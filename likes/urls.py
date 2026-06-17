from django.urls import path

from . import views

app_name = 'likes'

urlpatterns = [
    path('toggle/<int:post_id>/', views.LikeToggleView.as_view(), name='toggle'),
    path('post/<int:post_id>/', views.PostLikesView.as_view(), name='post-likes'),
]
