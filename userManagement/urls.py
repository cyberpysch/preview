from django.contrib import admin
from django.urls import path
from . import views
urlpatterns = [
    path('', views.login, name='login'),
    path('api/create-user/', views.create_user, name='create_user_api'),
    path("api/generate-username/", views.generate_username, name="generate_username"),
    path('dashboard/', views.dashboard, name='dashboard'),
]
