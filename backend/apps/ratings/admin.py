from django.contrib import admin
from .models import Rating


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['id', 'voluntyor', 'qariya', 'yulduz', 'created_at']
    list_filter = ['yulduz']
    search_fields = ['voluntyor__ism', 'qariya__ism']
    ordering = ['-created_at']
