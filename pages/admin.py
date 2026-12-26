from django.contrib import admin

from pages.models import Log, Setting, User

# Register your models here.


admin.site.register(User)
admin.site.register(Setting)
admin.site.register(Log)