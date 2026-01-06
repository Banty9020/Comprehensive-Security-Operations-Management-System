# buildings_management/forms.py

from django import forms
from .models import Visitor
from .models import Building


class VisitorPreRegistrationForm(forms.ModelForm):
    class Meta:
        model = Visitor
        # Ensure these field names are spelled correctly
        fields = ['name', 'contact_info', 'purpose_of_visit', 'expected_entry_time', 'expected_exit_time']
        widgets = {
            'expected_entry_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'expected_exit_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class PredictiveAnalysisForm(forms.Form):
    building = forms.ModelChoiceField(
        queryset=Building.objects.all(),
        empty_label="Select a Building",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

class PatrolRouteOptimizationForm(forms.Form):
    building = forms.ModelChoiceField(
        queryset=Building.objects.all(),
        empty_label="Select a Building",
        widget=forms.Select(attrs={'class': 'form-select'})
    )