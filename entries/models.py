# entries/models.py
from django.utils import timezone
from django.db import models
from users.models import CustomUser
from buildings_management.models import Building

class Entry(models.Model):
    ENTRY_TYPES = (
        ('delivery', 'Delivery'),
        ('car', 'Car'),
    )
    guard = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES)
    person_name = models.CharField(max_length=255)
    vehicle_number = models.CharField(max_length=50)
    flat_number = models.CharField(max_length=10, blank=True, null=True)
    photo = models.ImageField(upload_to='entry_photos/', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.entry_type} entry by {self.guard.username} for {self.building.name}"

class Notification(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    flat_number = models.CharField(max_length=10)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    type = models.CharField(max_length=50)

    def __str__(self):
        return f"Notification for {self.building.name}, Flat {self.flat_number}"
    

class Incident(models.Model):
    STATUS_CHOICES = (
        ('reported', 'Reported'),
        ('investigating', 'Investigating'),
        ('resolved', 'Resolved'),
    )
    TYPE_CHOICES = (
        ('theft', 'Theft'),
        ('suspicious_activity', 'Suspicious Activity'),
        ('maintenance_issue', 'Maintenance Issue'),
        ('other', 'Other'),
    )
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    location_description = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reported')
    reported_by_guard = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='reported_incidents')
    assigned_to_admin = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_incidents')

    def __str__(self):
        return f"Incident: {self.type} reported by {self.reported_by_guard.username}"
    


class Shift(models.Model):
    STATUS_CHOICES = (
        ('scheduled', 'Scheduled'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    )
    assigned_guard = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='shifts')
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')

    def __str__(self):
        return f"Shift for {self.assigned_guard.username} at {self.building.name}"

class AttendanceRecord(models.Model):
    STATUS_CHOICES = (
        ('on_time', 'On Time'),
        ('late', 'Late'),
        ('absent', 'Absent'),
    )
    guard = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='attendance')
    shift = models.OneToOneField(Shift, on_delete=models.CASCADE)
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    check_in_latitude = models.FloatField(null=True, blank=True)
    check_in_longitude = models.FloatField(null=True, blank=True)
    check_out_latitude = models.FloatField(null=True, blank=True)
    check_out_longitude = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='absent')

    def __str__(self):
        return f"Attendance for {self.guard.username} on {self.shift.start_time.date()}"
    
class Conversation(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now_add=True)
    subject = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Conversation #{self.id}"

class ConversationParticipant(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('conversation', 'user')

    def __str__(self):
        return f"{self.user.username} in Conversation #{self.conversation.id}"

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    read_status = models.BooleanField(default=False)

    def __str__(self):
        return f"Message from {self.sender.username} in Conversation #{self.conversation.id}"
    
class EmergencyAlert(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
    )
    ALERT_TYPES = (
        ('guard_panic', 'Guard Panic'),
        ('resident_panic', 'Resident Panic'),
    )
    alert_by_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='emergency_alerts')
    timestamp = models.DateTimeField(auto_now_add=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    message = models.TextField(blank=True, null=True)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)

    def __str__(self):
        return f"Emergency Alert by {self.alert_by_user.username}"
    
class FeedbackComplaint(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    TYPE_CHOICES = (
        ('feedback', 'Feedback'),
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
    )
    resident = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='feedback_complaints')
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    resolved_by_admin = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_complaints')

    def __str__(self):
        return f"{self.type} from {self.resident.username} at {self.building.name}"
    

class TrainingModule(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    content_url = models.URLField()
    target_roles = models.CharField(max_length=50, blank=True, null=True)
    category = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.title

class Resource(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    file = models.FileField(upload_to='resources/')
    category = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.title
    
class HandoverLog(models.Model):
    from_guard = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='handover_from')
    to_guard = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='handover_to')
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Handover from {self.from_guard.username} at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
class Asset(models.Model):
    CONDITION_CHOICES = (
        ('good', 'Good'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost'),
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    asset_tag = models.CharField(max_length=50, unique=True)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    assigned_to_guard = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='assets')
    assigned_to_building = models.ForeignKey(Building, on_delete=models.SET_NULL, null=True, blank=True, related_name='assets')
    last_checked = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.asset_tag})"
    
class DailyLogEntry(models.Model):
    CATEGORY_CHOICES = (
        ('patrol', 'Patrol'),
        ('observation', 'Observation'),
        ('routine_check', 'Routine Check'),
        ('other', 'Other'),
    )
    guard = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='daily_logs')
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    activity_description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='patrol')

    def __str__(self):
        return f"Daily Log by {self.guard.username} at {self.timestamp.date()}"
    

class GuardFeedback(models.Model):
    resident = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='guard_feedback')
    guard = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='received_feedback')
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])  # Rating from 1 to 5
    comments = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.resident.username} for {self.guard.username}"

    
class AccessControlSystem(models.Model):
    name = models.CharField(max_length=255)
    api_endpoint = models.URLField()
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='access_systems')
    credentials = models.TextField() # Encrypted API keys/tokens

    def __str__(self):
        return self.name

class AccessLog(models.Model):
    STATUS_CHOICES = (
        ('granted', 'Granted'),
        ('denied', 'Denied'),
    )
    system = models.ForeignKey(AccessControlSystem, on_delete=models.CASCADE, related_name='logs')
    card_id = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    access_point = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    linked_user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Access {self.status} for {self.card_id} at {self.access_point}"
    

class PredictiveAnalysis(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='predictive_analyses')
    analysis_time = models.DateTimeField(auto_now_add=True)
    predicted_threat_level = models.CharField(max_length=50, blank=True, null=True)
    recommendations = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Analysis for {self.building.name} on {self.analysis_time.strftime('%Y-%m-%d')}"
    
class IoTDevice(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('faulty', 'Faulty'),
    )
    TYPE_CHOICES = (
        ('motion_sensor', 'Motion Sensor'),
        ('smart_lock', 'Smart Lock'),
        ('gas_leak_sensor', 'Gas Leak Sensor'),
        ('smoke_detector', 'Smoke Detector'),
        ('other', 'Other'),
    )
    device_id = models.CharField(max_length=255, unique=True)
    device_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='iot_devices')
    location_description = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return f"{self.get_device_type_display()} at {self.building.name} - {self.device_id}"

class SensorReading(models.Model):
    device = models.ForeignKey(IoTDevice, on_delete=models.CASCADE, related_name='readings')
    timestamp = models.DateTimeField(auto_now_add=True)
    reading_type = models.CharField(max_length=50) # e.g., 'temperature', 'motion', 'status'
    value = models.CharField(max_length=255) # e.g., '25.5', 'detected', 'unlocked'

    def __str__(self):
        return f"Reading from {self.device.device_id} at {self.timestamp}"
    
class OptimizedRoute(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='optimized_routes')
    generated_time = models.DateTimeField(auto_now_add=True)
    route_data = models.JSONField()
    recommendations = models.TextField()

    def __str__(self):
        return f"Optimized route for {self.building.name} on {self.generated_time.strftime('%Y-%m-%d')}"