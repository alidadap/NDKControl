from django.contrib import admin
from django.urls import path

from installer.views import index, install_app, uninstall_app

urlpatterns = [
    path('', index),
    path('install/', install_app),
    path('uninstall/', uninstall_app),

]
