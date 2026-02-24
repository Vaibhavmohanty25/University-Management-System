from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
class User(AbstractUser):
    
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
    )
    
    role = models.CharField(max_length=20, choices = ROLE_CHOICES, blank=True, null=True)
    def __str__(self):
        return f"{self.username} ({self.role if self.role else 'No Role'})"