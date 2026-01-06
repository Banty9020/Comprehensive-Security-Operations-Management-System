# buildings_management/models.py

from io import BytesIO
import qrcode
from django.core.files import File
from django.db import models

class Area(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name

class Building(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True)
    water_supply_time = models.CharField(max_length=50)
    night_shift_arrival_time = models.CharField(max_length=50)
    def __str__(self):
        return f"{self.name} ({self.address})"

class Visitor(models.Model):
    name = models.CharField(max_length=255)
    contact_info = models.CharField(max_length=255)
    purpose_of_visit = models.TextField()
    # Use string reference for the ForeignKey to prevent circular import
    pre_registered_by_resident = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='preregistered_visitors')
    qr_code_data = models.TextField(blank=True, null=True)
    qr_code = models.ImageField(upload_to='visitor_qrcodes/', blank=True, null=True)
    expected_entry_time = models.DateTimeField()
    expected_exit_time = models.DateTimeField()

    def save(self, *args, **kwargs):
        if not self.qr_code:
            # Generate QR code data (e.g., visitor ID, name, building ID)
            # Ensure an ID exists by saving first if needed
            if self.id is None:
                super().save(*args, **kwargs)
            
            qr_data = f"VisitorID:{self.id}|Name:{self.name}|BuildingID:{self.pre_registered_by_resident.building.id}"
            self.qr_code_data = qr_data
            
            # Generate the QR code image
            qrcode_img = qrcode.make(qr_data)
            canvas = BytesIO()
            qrcode_img.save(canvas, 'PNG')
            self.qr_code.save(f"qr_code_{self.id}.png", File(canvas), save=False)
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Visitor: {self.name}"

class Visit(models.Model):
    STATUS_CHOICES = (
        ('checked_in', 'Checked In'),
        ('checked_out', 'Checked Out'),
        ('denied', 'Denied'),
    )
    visitor = models.ForeignKey(Visitor, on_delete=models.CASCADE)
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    # Use string reference for the ForeignKey to prevent circular import
    guard = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='processed_visits')
    actual_entry_time = models.DateTimeField(null=True, blank=True)
    actual_exit_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='checked_in')
    photo = models.ImageField(upload_to='visit_photos/', null=True, blank=True)

    def __str__(self):
        return f"Visit for {self.visitor.name} at {self.building.name}"