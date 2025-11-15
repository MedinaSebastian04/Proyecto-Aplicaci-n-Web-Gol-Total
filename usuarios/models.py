from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    telefono = models.CharField(max_length=15, blank=True, null=True)
    nombre_completo = models.CharField(max_length=100, blank=True, null=True)
    apellido = models.CharField(max_length=100, blank=True, null=True)
    foto = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return self.username
