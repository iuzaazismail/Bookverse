from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import CustomLoginView


urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
]