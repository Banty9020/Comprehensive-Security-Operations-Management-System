# users/api_views.py

from rest_framework import generics, permissions
from django.http import Http404  # Import Http404
from .models import GuardProfile
from .serializers import GuardProfileSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from buildings_management.models import Visitor, Visit
from django.shortcuts import get_object_or_404
from django.utils import timezone
import re
from django.db.models import Count
from django.http import JsonResponse
from entries.models import Incident, Entry


class GuardLocationUpdateAPIView(generics.UpdateAPIView):
    queryset = GuardProfile.objects.all()
    serializer_class = GuardProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # A guard can only update their own profile, not others.
        try:
            return GuardProfile.objects.get(user=self.request.user)
        except GuardProfile.DoesNotExist:
            # Raise a 404 error if the guard profile doesn't exist
            # This is a good way to handle unexpected data states.
            raise Http404

class GuardLocationsListAPIView(generics.ListAPIView):
    queryset = GuardProfile.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    serializer_class = GuardProfileSerializer
    permission_classes = [permissions.IsAuthenticated]


class QRCodeProcessAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        qr_data = request.data.get('qr_data')
        if not qr_data:
            return Response({'error': 'No QR data provided'}, status=status.HTTP_400_BAD_REQUEST)

        # Extract VisitorID from the QR data
        match = re.search(r'VisitorID:(\d+)', qr_data)
        if not match:
            return Response({'error': 'Invalid QR code data'}, status=status.HTTP_400_BAD_REQUEST)

        visitor_id = match.group(1)

        # Find the visitor and check if they are expected
        try:
            visitor = Visitor.objects.get(id=visitor_id)
        except Visitor.DoesNotExist:
            return Response({'error': 'Visitor not found'}, status=status.HTTP_404_NOT_FOUND)

        # Check if a visit already exists for this visitor
        if Visit.objects.filter(visitor=visitor, actual_exit_time__isnull=True).exists():
            return Response({'message': 'Visitor already checked in'}, status=status.HTTP_200_OK)

        # Create a new Visit record
        Visit.objects.create(
            visitor=visitor,
            building=request.user.building, # Assumes guard is logged in
            guard=request.user,
            actual_entry_time=timezone.now(),
            status='checked_in'
        )

        return Response({'message': 'Visitor checked in successfully'}, status=status.HTTP_200_OK)
    

class EntryVolumeAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        if request.user.role != 'super_admin':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

        # Aggregate entries by building
        data = Entry.objects.values('building__name').annotate(total_entries=Count('id')).order_by('-total_entries')

        return JsonResponse(list(data), safe=False)

class IncidentTrendAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        if request.user.role != 'super_admin':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

        # Aggregate incidents by type
        data = Incident.objects.values('type').annotate(total_incidents=Count('id')).order_by('-total_incidents')

        return JsonResponse(list(data), safe=False)