from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import AccessControlSystem, AccessLog, CustomUser
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import IoTDevice, SensorReading

class AccessLogAPIView(APIView):
    def post(self, request, *args, **kwargs):
        # We assume the external system sends a payload with specific data
        system_id = request.data.get('system_id')
        card_id = request.data.get('card_id')
        access_point = request.data.get('access_point')
        status_code = request.data.get('status')

        # Basic validation
        if not all([system_id, card_id, access_point, status_code]):
            return Response({'error': 'Missing data in payload'}, status=status.HTTP_400_BAD_REQUEST)

        # Find the AccessControlSystem record
        try:
            system = AccessControlSystem.objects.get(id=system_id)
        except AccessControlSystem.DoesNotExist:
            return Response({'error': 'Invalid system ID'}, status=status.HTTP_404_NOT_FOUND)

        # Optionally link to a user
        linked_user = None
        try:
            # Assuming card_id corresponds to a username or other identifier
            linked_user = CustomUser.objects.get(username=card_id)
        except CustomUser.DoesNotExist:
            pass # User not found, but we can still log the access event

        # Create the AccessLog entry
        AccessLog.objects.create(
            system=system,
            card_id=card_id,
            access_point=access_point,
            status=status_code,
            linked_user=linked_user,
        )

        return Response({'message': 'Access log received successfully'}, status=status.HTTP_201_CREATED)


class SensorReadingAPIView(APIView):
    def post(self, request, *args, **kwargs):
        device_id = request.data.get('device_id')
        reading_type = request.data.get('reading_type')
        value = request.data.get('value')

        # Basic validation
        if not all([device_id, reading_type, value]):
            return Response({'error': 'Missing data in payload'}, status=status.HTTP_400_BAD_REQUEST)

        # Find the IoTDevice record
        try:
            device = IoTDevice.objects.get(device_id=device_id)
        except IoTDevice.DoesNotExist:
            return Response({'error': 'Invalid device ID'}, status=status.HTTP_404_NOT_FOUND)

        # Create the SensorReading entry
        SensorReading.objects.create(
            device=device,
            reading_type=reading_type,
            value=value
        )

        return Response({'message': 'Sensor reading received successfully'}, status=status.HTTP_201_CREATED)