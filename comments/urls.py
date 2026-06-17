from django.urls import path

from . import views

app_name = 'comments'

urlpatterns = [
    path('post/<int:post_id>/', views.CommentListView.as_view(), name='list'),
    path('post/<int:post_id>/create/', views.CommentCreateView.as_view(), name='create'),
    path('<int:pk>/delete/', views.CommentDeleteView.as_view(), name='delete'),
]
