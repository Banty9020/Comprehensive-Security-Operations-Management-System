# users/urls.py

from django.urls import path
from .api_views import GuardLocationUpdateAPIView, GuardLocationsListAPIView, QRCodeProcessAPIView, EntryVolumeAPIView, IncidentTrendAPIView
from .views import scan_qr_code # Import the scan_qr_code view

app_name = 'users'

urlpatterns = [
    path('api/update-location/', GuardLocationUpdateAPIView.as_view(), name='update_location_api'),
    path('api/guard-locations/', GuardLocationsListAPIView.as_view(), name='guard_locations_api'),
    path('scan-qr-code/', scan_qr_code, name='scan_qr_code'),
    path('api/process-qr-code/', QRCodeProcessAPIView.as_view(), name='process_qr_code'), # New API URL
    path('api/entry-volume/', EntryVolumeAPIView.as_view(), name='entry_volume_api'),
    path('api/incident-trend/', IncidentTrendAPIView.as_view(), name='incident_trend_api'),
]