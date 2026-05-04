from django.db import models
from django.conf import settings


class Request(models.Model):
    TURI_CHOICES = [
        ('dori', 'Dori'),
        ('shifokor', 'Shifokor'),
        ('dokon', "Do'kon"),
        ('suhbat', 'Suhbat'),
        ('boshqa', 'Boshqa'),
    ]

    HOLATI_CHOICES = [
        ('kutilmoqda', 'Kutilmoqda'),
        ('qabul_qilindi', 'Qabul qilindi'),
        ('bajarildi', 'Bajarildi'),
        ('bekor', 'Bekor'),
    ]

    qariya = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mening_sorovlarim'
    )
    voluntyor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='qabul_qilingan_sorovlar',
        null=True, blank=True
    )
    turi = models.CharField(max_length=20, choices=TURI_CHOICES)
    tavsif = models.TextField()
    manzil = models.CharField(max_length=200)
    tuman = models.CharField(max_length=100, blank=True, null=True)
    lat = models.FloatField(blank=True, null=True)
    lon = models.FloatField(blank=True, null=True)
    holati = models.CharField(max_length=30, choices=HOLATI_CHOICES, default='kutilmoqda')
    rasm = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'requests'
        verbose_name = "So'rov"
        verbose_name_plural = "So'rovlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_turi_display()} - {self.qariya.ism} ({self.get_holati_display()})"
