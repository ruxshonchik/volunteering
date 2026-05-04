from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Rating(models.Model):
    sorov = models.OneToOneField(
        'requests_app.Request',
        on_delete=models.CASCADE,
        related_name='baho'
    )
    qariya = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='berilgan_baholar'
    )
    voluntyor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='olingan_baholar'
    )
    yulduz = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    izoh = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ratings'
        verbose_name = 'Baho'
        verbose_name_plural = 'Baholar'

    def __str__(self):
        return f"{self.voluntyor.ism} — {self.yulduz} yulduz"
