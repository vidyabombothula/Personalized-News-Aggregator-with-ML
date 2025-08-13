
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('preferences/', views.preferences, name='preferences'),
    path('click/<int:pk>/', views.track_click, name='track_click'),
    path('bookmark/<int:pk>/', views.bookmark_toggle, name='bookmark_toggle'),
    path('bookmarks/', views.bookmarks, name='bookmarks'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='news/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
