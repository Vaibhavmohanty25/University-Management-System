from django.db import models

# Create your models here.
from django.conf import settings

class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=200)
    semester = models.IntegerField(default=1)
    def __str__(self):
        return self.user.username