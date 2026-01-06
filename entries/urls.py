# entries/urls.py

from django.urls import path
from .api_views import AccessLogAPIView, SensorReadingAPIView

app_name = 'entries'

urlpatterns = [
    path('api/access-log/', AccessLogAPIView.as_view(), name='access_log_api'),
    path('api/sensor-reading/', SensorReadingAPIView.as_view(), name='sensor_reading_api'),
]