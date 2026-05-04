from django.contrib import admin
from .models import Request


@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'qariya', 'voluntyor', 'turi', 'holati', 'tuman', 'created_at']
    list_filter = ['turi', 'holati', 'tuman']
    search_fields = ['qariya__ism', 'tavsif', 'manzil']
    ordering = ['-created_at']
    raw_id_fields = ['qariya', 'voluntyor']
