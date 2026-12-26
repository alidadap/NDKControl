from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('GiveMeApp/', include('GiveMeApp.urls')),
    path("installer/", include("installer.urls")),
    path("ndkcontrol-admin/", admin.site.urls),
    path("", include("pages.urls")),
]









































