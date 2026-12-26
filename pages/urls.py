from django.contrib import admin
from django.urls import path
from .views import clear_logs, dashboard, log_out, login, register, users

urlpatterns = [
    
    path('', dashboard),
    path('clear-logs/', clear_logs),
    path('users/<cmd>', users),
    path('users/', users),
    path('login/', login),
    path('logout/', log_out),
    path('register/', register),

]


