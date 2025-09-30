from django.db import models
# users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True, null=True)
    is_seller = models.BooleanField(default=False)
    # ajouter d'autres champs si besoin: address, company, etc.

    def __str__(self):
        return self.username
