# entries/forms.py

from django import forms
from .models import Entry, Incident, Message, EmergencyAlert, FeedbackComplaint
from .models import HandoverLog
from users.models import CustomUser
from .models import DailyLogEntry
from .models import GuardFeedback


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ['entry_type', 'person_name', 'vehicle_number', 'flat_number', 'photo']
        widgets = {
            'entry_type': forms.RadioSelect(choices=Entry.ENTRY_TYPES),
            'flat_number': forms.TextInput(attrs={'placeholder': 'e.g., A-101'}),
        }

class IncidentForm(forms.ModelForm):
    class Meta:
        model = Incident
        fields = ['type', 'description', 'location_description', 'latitude', 'longitude']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location_description': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

class IncidentStatusForm(forms.ModelForm):
    class Meta:
        model = Incident
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Type your message...'}),
        }


class EmergencyAlertForm(forms.ModelForm):
    class Meta:
        model = EmergencyAlert
        fields = ['message', 'latitude', 'longitude']
        widgets = {
            'message': forms.HiddenInput(),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

class FeedbackComplaintForm(forms.ModelForm):
    class Meta:
        model = FeedbackComplaint
        fields = ['type', 'message']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-select'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class HandoverLogForm(forms.ModelForm):
    to_guard = forms.ModelChoiceField(
        queryset=CustomUser.objects.filter(role='guard'),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = HandoverLog
        fields = ['notes', 'to_guard']
        widgets = {
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }



class DailyLogEntryForm(forms.ModelForm):
    class Meta:
        model = DailyLogEntry
        fields = ['category', 'activity_description']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'activity_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class GuardFeedbackForm(forms.ModelForm):
    class Meta:
        model = GuardFeedback
        fields = ['rating', 'comments']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }