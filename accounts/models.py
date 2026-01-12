from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = [
        ('buyer', 'Buyer'),
        ('supplier', 'Supplier'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='buyer')
    
    def __str__(self):
        return f"{self.username} ({self.role})"
