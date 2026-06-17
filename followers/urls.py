from django.urls import path

from . import views

app_name = 'followers'

urlpatterns = [
    path('toggle/<str:username>/', views.FollowToggleView.as_view(), name='toggle'),
    path('<str:username>/followers/', views.FollowersListView.as_view(), name='followers'),
    path('<str:username>/following/', views.FollowingListView.as_view(), name='following'),
    path('<str:username>/is-following/', views.IsFollowingView.as_view(), name='is-following'),
]
