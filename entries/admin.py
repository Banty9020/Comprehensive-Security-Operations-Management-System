# entries/admin.py

from django.contrib import admin
from .models import Entry, Notification, Incident, Shift, AttendanceRecord
from .models import Conversation, ConversationParticipant, Message, EmergencyAlert, FeedbackComplaint
from .models import TrainingModule, Resource, HandoverLog, Asset, DailyLogEntry, GuardFeedback, AccessControlSystem, AccessLog
from .models import PredictiveAnalysis, IoTDevice, SensorReading, OptimizedRoute
admin.site.register(Entry)
admin.site.register(Notification)
admin.site.register(Incident)
admin.site.register(Shift)
admin.site.register(AttendanceRecord)
admin.site.register(Conversation)
admin.site.register(ConversationParticipant)
admin.site.register(Message)
admin.site.register(EmergencyAlert)
admin.site.register(FeedbackComplaint)
admin.site.register(TrainingModule)
admin.site.register(Resource)
admin.site.register(HandoverLog)
admin.site.register(Asset)
admin.site.register(DailyLogEntry)
admin.site.register(GuardFeedback)
admin.site.register(AccessControlSystem)
admin.site.register(AccessLog)
admin.site.register(PredictiveAnalysis)
admin.site.register(IoTDevice)
admin.site.register(SensorReading)
admin.site.register(OptimizedRoute)