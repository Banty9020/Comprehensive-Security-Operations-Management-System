# users/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, GuardProfile

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'building', 'area']
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role', 'building', 'area')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(GuardProfile)