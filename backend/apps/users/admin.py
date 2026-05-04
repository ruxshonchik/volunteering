from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['ism', 'telefon', 'rol', 'faol', 'created_at']
    list_filter = ['rol', 'faol']
    search_fields = ['ism', 'telefon', 'telegram']
    ordering = ['-created_at']
    fieldsets = (
        (None, {'fields': ('telefon', 'password')}),
        ('Shaxsiy ma\'lumot', {'fields': ('ism', 'telegram', 'rasm', 'bio')}),
        ('Manzil', {'fields': ('manzil', 'tuman', 'lat', 'lon')}),
        ('Ruxsatlar', {'fields': ('rol', 'faol', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Sanalar', {'fields': ('last_login', 'created_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('telefon', 'ism', 'rol', 'password1', 'password2'),
        }),
    )
    readonly_fields = ['created_at']
