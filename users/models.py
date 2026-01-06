# users/models.py
from django.utils.translation import gettext_lazy as _ # New import
from django.contrib.auth.models import AbstractUser
from django.db import models
from buildings_management.models import Building, Area


class CustomUser(AbstractUser):
    # ... (Your existing code for CustomUser)
    ROLE_CHOICES = (
        ('resident', _('Resident')),
        ('guard', _('Guard')),
        ('building_admin', _('Building Admin')),
        ('area_admin', _('Area Admin')),
        ('super_admin', _('Super Admin')),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='resident')
    building = models.ForeignKey(Building, on_delete=models.SET_NULL, null=True, blank=True)
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True) # <-- Add this line

    def __str__(self):
        return self.username

class GuardProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True)
    experience = models.TextField(blank=True)
    qualification = models.CharField(max_length=255, blank=True)
    origin = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    photo = models.ImageField(upload_to='guard_photos/', null=True, blank=True)

    def __str__(self):
        return f"Profile for {self.user.username}"
    
