from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('home/', views.home_view),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile_view, name='profile_view'),
    path('profile/<str:username>/', views.user_profile_view, name='user_profile'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
