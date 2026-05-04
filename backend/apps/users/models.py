from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
import random
import string


class UserManager(BaseUserManager):
    def create_user(self, telefon, parol, **extra_fields):
        if not telefon:
            raise ValueError('Telefon raqam kiritilishi shart')
        user = self.model(telefon=telefon, **extra_fields)
        user.set_password(parol)
        user.save(using=self._db)
        return user

    def create_superuser(self, telefon, parol, **extra_fields):
        extra_fields.setdefault('rol', 'admin')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(telefon, parol, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROL_CHOICES = [
        ('qariya', 'Qariya'),
        ('voluntyor', 'Voluntyor'),
        ('admin', 'Admin'),
    ]

    ism = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20, unique=True)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='qariya')
    manzil = models.CharField(max_length=200, blank=True, null=True)
    tuman = models.CharField(max_length=100, blank=True, null=True)
    lat = models.FloatField(blank=True, null=True)
    lon = models.FloatField(blank=True, null=True)
    faol = models.BooleanField(default=True)
    rasm = models.URLField(max_length=500, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)

    # Parolni tiklash uchun
    reset_code = models.CharField(max_length=6, blank=True, null=True)
    reset_code_expires = models.DateTimeField(blank=True, null=True)

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'telefon'
    REQUIRED_FIELDS = ['ism']

    class Meta:
        db_table = 'users'
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'

    def __str__(self):
        return f"{self.ism} ({self.telefon})"

    def generate_reset_code(self):
        self.reset_code = ''.join(random.choices(string.digits, k=6))
        from django.utils import timezone
        from datetime import timedelta
        self.reset_code_expires = timezone.now() + timedelta(minutes=10)
        self.save()
        return self.reset_code

    @property
    def rasm_url(self):
        return self.rasm or None
