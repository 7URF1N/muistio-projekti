from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('notes/new/', views.create_note, name='create'),
    path('notes/<int:pk>/', views.detail, name='detail'),
    path('phrase/set/', views.set_phrase, name='set_phrase'),
    path('phrase/verify/', views.verify_phrase, name='verify_phrase'),
]
