from django.db import models

# Create your models here.

class User(models.Model):

    name = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=256)
    permissions = models.JSONField(default=list)
    
    
class Setting(models.Model):
    
    key = models.CharField(max_length=50)
    value = models.CharField(max_length=256)

class Log(models.Model):
    icon = models.CharField(max_length=256)
    app_name = models.CharField(max_length=50)
    log = models.CharField(max_length=256)