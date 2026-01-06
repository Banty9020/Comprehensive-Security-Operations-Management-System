# users/serializers.py

from rest_framework import serializers
from .models import GuardProfile

class GuardProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = GuardProfile
        fields = ['user', 'latitude', 'longitude']