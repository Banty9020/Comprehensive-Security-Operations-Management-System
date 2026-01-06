# users/views.py
from entries.forms import EntryForm, IncidentForm
from entries.models import Entry, Notification, Incident
from django.db.models import Q
from users.models import CustomUser
from buildings_management.models import Building, Area
from entries.models import Entry, Notification
from entries.forms import EntryForm
from django.contrib.auth import login
from .forms import CustomUserCreationForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from buildings_management.models import Building
from users.models import GuardProfile
from buildings_management.models import Visitor, Visit
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.http import HttpResponse, Http404
from entries.forms import IncidentStatusForm
from entries.models import Shift, AttendanceRecord
from entries.models import Conversation, ConversationParticipant
from entries.models import Message
from entries.forms import MessageForm
from entries.forms import EmergencyAlertForm
from entries.models import EmergencyAlert
from django.urls import reverse
from entries.forms import FeedbackComplaintForm
from entries.models import FeedbackComplaint
from entries.models import TrainingModule, Resource
from entries.forms import HandoverLogForm
from entries.models import HandoverLog
from entries.models import Asset
from entries.forms import DailyLogEntryForm
from entries.models import DailyLogEntry
from entries.forms import GuardFeedbackForm
from entries.models import GuardFeedback
from entries.models import GuardFeedback
from entries.models import Incident, DailyLogEntry, PredictiveAnalysis
from buildings_management.forms import PredictiveAnalysisForm
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from entries.models import Incident, DailyLogEntry, OptimizedRoute
from buildings_management.forms import PatrolRouteOptimizationForm
from django.db.models import Q


def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
        else:
            # Add this line to print errors to your console
            print(form.errors)
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def dashboard(request):
    user = request.user
    if user.role == 'resident':
        notifications = Notification.objects.filter(building=user.building).order_by('-timestamp')
        building_info = user.building
        watchman_profile = None
        watchman_user = None

        try:
            guard_user = CustomUser.objects.filter(role='guard', building=building_info).first()
            if guard_user:
                watchman_profile = GuardProfile.objects.get(user=guard_user)
                watchman_user = guard_user # Store the user object for the form
        except GuardProfile.DoesNotExist:
            pass

        feedback_form = FeedbackComplaintForm()
        guard_feedback_form = GuardFeedbackForm() # New form instance

        # Check for unsubmitted guard feedback from this resident
        has_submitted_feedback = GuardFeedback.objects.filter(resident=user, guard=watchman_user).exists() if watchman_user else False

        if request.method == 'POST':
            if 'submit_feedback_complaint' in request.POST:
                feedback_form = FeedbackComplaintForm(request.POST)
                if feedback_form.is_valid():
                    feedback = feedback_form.save(commit=False)
                    feedback.resident = user
                    feedback.building = user.building
                    feedback.save()
                    return redirect('dashboard')
            elif 'submit_guard_feedback' in request.POST and watchman_user:
                guard_feedback_form = GuardFeedbackForm(request.POST)
                if guard_feedback_form.is_valid():
                    feedback = guard_feedback_form.save(commit=False)
                    feedback.resident = user
                    feedback.guard = watchman_user
                    feedback.save()
                    return redirect('dashboard')

        context = {
            'notifications': notifications,
            'building_info': building_info,
            'watchman_profile': watchman_profile,
            'watchman_user': watchman_user, # Pass this to the template for the form
            'feedback_form': feedback_form,
            'guard_feedback_form': guard_feedback_form, # Pass new form to template
            'has_submitted_feedback': has_submitted_feedback,
        }
        return render(request, 'users/resident_dashboard.html', context)

    elif user.role == 'guard':
        entry_form = EntryForm()
        incident_form = IncidentForm()
        daily_log_form = DailyLogEntryForm()
        
        recent_entries = Entry.objects.filter(guard=user).order_by('-timestamp')[:5]
        recent_incidents = Incident.objects.filter(reported_by_guard=user).order_by('-timestamp')[:5]
        recent_daily_logs = DailyLogEntry.objects.filter(guard=user).order_by('-timestamp')[:5]

        # Get shift information
        now = timezone.now()
        scheduled_shift = Shift.objects.filter(assigned_guard=user, status='scheduled', start_time__lte=now, end_time__gte=now).first()
        active_shift = Shift.objects.filter(assigned_guard=user, status='active').first()
        
        # Check for unread handovers
        unread_handover = HandoverLog.objects.filter(to_guard=user, is_read=False).exists()

        if request.method == 'POST':
            if 'log_entry' in request.POST:
                entry_form = EntryForm(request.POST, request.FILES)
                if entry_form.is_valid():
                    entry = entry_form.save(commit=False)
                    entry.guard = user
                    entry.building = user.building
                    entry.save()
                    if entry.flat_number:
                        Notification.objects.create(
                            building=user.building,
                            flat_number=entry.flat_number,
                            message=f"{entry.get_entry_type_display()} for flat {entry.flat_number} from {entry.person_name}.",
                            type=entry.entry_type
                        )
                    return redirect('dashboard')
            elif 'report_incident' in request.POST:
                incident_form = IncidentForm(request.POST)
                if incident_form.is_valid():
                    incident = incident_form.save(commit=False)
                    incident.reported_by_guard = user
                    incident.save()
                    return redirect('dashboard')
            elif 'submit_daily_log' in request.POST:
                daily_log_form = DailyLogEntryForm(request.POST)
                if daily_log_form.is_valid():
                    daily_log = daily_log_form.save(commit=False)
                    daily_log.guard = user
                    daily_log.building = user.building
                    daily_log.save()
                    return redirect('dashboard')
        
        context = {
            'entry_form': entry_form,
            'incident_form': incident_form,
            'daily_log_form': daily_log_form,
            'recent_entries': recent_entries,
            'recent_incidents': recent_incidents,
            'recent_daily_logs': recent_daily_logs,
            'scheduled_shift': scheduled_shift,
            'active_shift': active_shift,
            'unread_handover': unread_handover,
        }
        return render(request, 'users/guard_dashboard.html', context)
    
    elif user.role == 'building_admin':
        if not user.building:
            return HttpResponse("You are not assigned to a building.", status=403)

        building = user.building
        entries = Entry.objects.filter(building=building).order_by('-timestamp')[:10]
        notifications = Notification.objects.filter(building=building).order_by('-timestamp')[:10]

        context = {
            'building': building,
            'entries': entries,
            'notifications': notifications,
        }
        return render(request, 'users/building_admin_dashboard.html', context)
    



    elif user.role == 'area_admin':
        if not user.area: # Assuming you've added an area field to CustomUser
            return HttpResponse("You are not assigned to an area.", status=403)

        buildings_in_area = Building.objects.filter(area=user.area)
        selected_building = None
        entries = []
        notifications = []

        building_id = request.GET.get('building_id')
        if building_id:
            try:
                selected_building = buildings_in_area.get(id=building_id)
                entries = Entry.objects.filter(building=selected_building).order_by('-timestamp')[:10]
                notifications = Notification.objects.filter(building=selected_building).order_by('-timestamp')[:10]
            except Building.DoesNotExist:
                pass

        context = {
            'area': user.area,
            'buildings_in_area': buildings_in_area,
            'selected_building': selected_building,
            'entries': entries,
            'notifications': notifications,
        }
        return render(request, 'users/area_admin_dashboard.html', context)
    



    elif user.role == 'super_admin':
        total_users = CustomUser.objects.count()
        total_guards = CustomUser.objects.filter(role='guard').count()
        total_buildings = Building.objects.count()
        total_areas = Area.objects.count()

        context = {
            'total_users': total_users,
            'total_guards': total_guards,
            'total_buildings': total_buildings,
            'total_areas': total_areas,
        }
        return render(request, 'users/super_admin_dashboard.html', context)


    return HttpResponse("Unauthorized", status=403)




# Decorator to restrict access to admins
def admin_required(function):
    def wrap(request, *args, **kwargs):
        user = request.user
        if user.is_authenticated and (user.role in ['building_admin', 'area_admin', 'super_admin'] or user.is_superuser):
            return function(request, *args, **kwargs)
        else:
            return HttpResponse("Unauthorized", status=403)
    return wrap

@admin_required
def guard_map_view(request):
    return render(request, 'users/guard_map.html')




@login_required
def visitor_check_in(request):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    query = request.GET.get('query')
    visitors = Visitor.objects.none()

    if query:
        visitors = Visitor.objects.filter(
            Q(name__icontains=query) | Q(contact_info__icontains=query)
        ).order_by('-expected_entry_time')

    context = {
        'query': query,
        'visitors': visitors,
    }
    return render(request, 'users/visitor_check_in.html', context)

@login_required
def process_check_in(request, visitor_id):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    visitor = get_object_or_404(Visitor, id=visitor_id)

    if request.method == 'POST':
        # Create a new Visit record
        Visit.objects.create(
            visitor=visitor,
            building=request.user.building,
            guard=request.user,
            actual_entry_time=timezone.now(),
            status='checked_in'
        )
        # You can add a success message here
        return redirect('visitor_check_in')

    context = {
        'visitor': visitor
    }
    return render(request, 'users/confirm_check_in.html', context)


@login_required
def visitor_check_in(request):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    query = request.GET.get('query')
    visitors = Visitor.objects.none()

    if query:
        visitors = Visitor.objects.filter(
            Q(name__icontains=query) | Q(contact_info__icontains=query)
        ).order_by('-expected_entry_time')

    context = {
        'query': query,
        'visitors': visitors,
    }
    return render(request, 'users/visitor_check_in.html', context)

@login_required
def process_check_in(request, visitor_id):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    visitor = get_object_or_404(Visitor, id=visitor_id)

    if request.method == 'POST':
        # Create a new Visit record
        Visit.objects.create(
            visitor=visitor,
            building=request.user.building,
            guard=request.user,
            actual_entry_time=timezone.now(),
            status='checked_in'
        )
        # You can add a success message here
        return redirect('visitor_check_in')

    context = {
        'visitor': visitor
    }
    return render(request, 'users/confirm_check_in.html', context)


@login_required
def manage_incidents(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    incidents = Incident.objects.none()

    if user.role == 'building_admin' and user.building:
        incidents = Incident.objects.filter(reported_by_guard__building=user.building).order_by('-timestamp')
    elif user.role == 'area_admin' and user.area:
        incidents = Incident.objects.filter(reported_by_guard__building__area=user.area).order_by('-timestamp')
    elif user.role == 'super_admin':
        incidents = Incident.objects.all().order_by('-timestamp')

    context = {
        'incidents': incidents,
    }
    return render(request, 'users/manage_incidents.html', context)



@login_required
def incident_detail(request, incident_id):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    incident = get_object_or_404(Incident, id=incident_id)

    # Security check
    if user.role == 'building_admin' and incident.reported_by_guard.building != user.building:
        return HttpResponse("Unauthorized", status=403)
    elif user.role == 'area_admin' and incident.reported_by_guard.building.area != user.area:
        return HttpResponse("Unauthorized", status=403)

    if request.method == 'POST':
        form = IncidentStatusForm(request.POST, instance=incident)
        if form.is_valid():
            form.save()
            # You can add a success message here
            return redirect('incident_detail', incident_id=incident.id)
    else:
        form = IncidentStatusForm(instance=incident)

    context = {
        'incident': incident,
        'form': form,
    }
    return render(request, 'users/incident_detail.html', context)




@login_required
def guard_check_in_out(request):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    now = timezone.now()
    active_shift = Shift.objects.filter(assigned_guard=request.user, status='active').first()
    scheduled_shift = Shift.objects.filter(assigned_guard=request.user, status='scheduled', start_time__lte=now, end_time__gte=now).first()

    if 'check_in' in request.POST and scheduled_shift:
        # ... (existing check-in logic)
        return redirect('dashboard')

    elif 'check_out' in request.POST and active_shift:
        # Update the existing attendance record
        attendance_record = AttendanceRecord.objects.get(guard=request.user, shift=active_shift)
        attendance_record.check_out_time = now
        attendance_record.status = 'completed'
        attendance_record.save()

        active_shift.status = 'completed'
        active_shift.save()

        # Redirect to the handover form after check-out
        return redirect('handover_form', shift_id=active_shift.id)

    return redirect('dashboard')


@login_required
def manage_attendance(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    attendance_records = AttendanceRecord.objects.none()

    if user.role == 'building_admin' and user.building:
        attendance_records = AttendanceRecord.objects.filter(shift__building=user.building).order_by('-shift__start_time')
    elif user.role == 'area_admin' and user.area:
        attendance_records = AttendanceRecord.objects.filter(shift__building__area=user.area).order_by('-shift__start_time')
    elif user.role == 'super_admin':
        attendance_records = AttendanceRecord.objects.all().order_by('-shift__start_time')

    context = {
        'attendance_records': attendance_records,
    }
    return render(request, 'users/manage_attendance.html', context)

@login_required
def conversation_list(request):
    user = request.user
    conversations = Conversation.objects.filter(conversationparticipant__user=user).order_by('-last_updated')

    context = {
        'conversations': conversations
    }
    return render(request, 'users/conversation_list.html', context)


@login_required
def conversation_detail(request, conversation_id):
    user = request.user
    conversation = get_object_or_404(Conversation, id=conversation_id)

    # Security check: Ensure the user is a participant in this conversation
    if not ConversationParticipant.objects.filter(conversation=conversation, user=user).exists():
        return HttpResponse("Unauthorized", status=403)

    messages = Message.objects.filter(conversation=conversation).order_by('timestamp')
    form = MessageForm()

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.conversation = conversation
            message.sender = user
            message.save()
            conversation.last_updated = timezone.now()
            conversation.save()
            return redirect('conversation_detail', conversation_id=conversation.id)

    context = {
        'conversation': conversation,
        'messages': messages,
        'form': form,
    }
    return render(request, 'users/conversation_detail.html', context)


@login_required
def trigger_emergency_alert(request):
    if request.method == 'POST':
        form = EmergencyAlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.alert_by_user = request.user
            if request.user.role == 'guard':
                alert.alert_type = 'guard_panic'
            else:
                alert.alert_type = 'resident_panic'
            alert.save()

            # In a real-time system, you would notify admins here
            # (e.g., using Django Channels)

            return redirect('dashboard')
    return redirect('dashboard')


@login_required
def manage_alerts(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    alerts = EmergencyAlert.objects.none()

    if user.role == 'building_admin' and user.building:
        alerts = EmergencyAlert.objects.filter(alert_by_user__building=user.building).order_by('-timestamp')
    elif user.role == 'area_admin' and user.area:
        alerts = EmergencyAlert.objects.filter(alert_by_user__building__area=user.area).order_by('-timestamp')
    elif user.role == 'super_admin':
        alerts = EmergencyAlert.objects.all().order_by('-timestamp')

    # Handle POST request to update alert status
    if request.method == 'POST':
        alert_id = request.POST.get('alert_id')
        new_status = request.POST.get('status')
        if alert_id and new_status:
            try:
                alert = alerts.get(id=alert_id)
                alert.status = new_status
                alert.save()
                # You can add a success message here
            except EmergencyAlert.DoesNotExist:
                pass
            return redirect('manage_alerts')

    context = {
        'alerts': alerts,
    }
    return render(request, 'users/manage_alerts.html', context)


@login_required
def submit_feedback(request):
    if request.user.role != 'resident':
        return HttpResponse("Unauthorized", status=403)

    if request.method == 'POST':
        form = FeedbackComplaintForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.resident = request.user
            feedback.building = request.user.building
            feedback.save()
            # You can add a success message here
            return redirect('dashboard')
    else:
        form = FeedbackComplaintForm()

    context = {
        'form': form
    }
    return render(request, 'users/submit_feedback.html', context)




@login_required
def manage_feedback(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    feedback_records = FeedbackComplaint.objects.none()

    if user.role == 'building_admin' and user.building:
        feedback_records = FeedbackComplaint.objects.filter(building=user.building).order_by('-timestamp')
    elif user.role == 'area_admin' and user.area:
        feedback_records = FeedbackComplaint.objects.filter(building__area=user.area).order_by('-timestamp')
    elif user.role == 'super_admin':
        feedback_records = FeedbackComplaint.objects.all().order_by('-timestamp')

    # Handle POST request to update feedback status
    if request.method == 'POST':
        feedback_id = request.POST.get('feedback_id')
        new_status = request.POST.get('status')
        if feedback_id and new_status:
            try:
                feedback = get_object_or_404(FeedbackComplaint, id=feedback_id)
                feedback.status = new_status
                feedback.resolved_by_admin = user
                feedback.save()
            except Http404:
                pass
            return redirect('manage_feedback')

    context = {
        'feedback_records': feedback_records,
    }
    return render(request, 'users/manage_feedback.html', context)


@login_required
def training_and_resources(request):
    user = request.user
    if user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    training_modules = TrainingModule.objects.all().order_by('title')
    resources = Resource.objects.all().order_by('title')

    context = {
        'training_modules': training_modules,
        'resources': resources,
    }
    return render(request, 'users/training_and_resources.html', context)


@login_required
def handover_form(request, shift_id):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    shift = get_object_or_404(Shift, id=shift_id)

    if request.method == 'POST':
        form = HandoverLogForm(request.POST)
        if form.is_valid():
            handover = form.save(commit=False)
            handover.from_guard = request.user
            handover.shift = shift
            handover.save()
            # You can add a success message here
            return redirect('dashboard')
    else:
        form = HandoverLogForm()

    context = {
        'form': form,
        'shift': shift
    }
    return render(request, 'users/handover_form.html', context)



@login_required
def view_handover(request):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    handover = HandoverLog.objects.filter(to_guard=request.user, is_read=False).order_by('-timestamp').first()

    if request.method == 'POST':
        if 'mark_as_read' in request.POST and handover:
            handover.is_read = True
            handover.save()
            return redirect('dashboard')

    context = {
        'handover': handover
    }
    return render(request, 'users/view_handover.html', context)



@login_required
def manage_assets(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    assets = Asset.objects.none()

    if user.role == 'building_admin' and user.building:
        assets = Asset.objects.filter(Q(assigned_to_building=user.building) | Q(assigned_to_guard__building=user.building)).order_by('asset_tag')
    elif user.role == 'area_admin' and user.area:
        assets = Asset.objects.filter(Q(assigned_to_building__area=user.area) | Q(assigned_to_guard__building__area=user.area)).order_by('asset_tag')
    elif user.role == 'super_admin':
        assets = Asset.objects.all().order_by('asset_tag')

    context = {
        'assets': assets,
    }
    return render(request, 'users/manage_assets.html', context)


@login_required
def manage_daily_logs(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    daily_logs = DailyLogEntry.objects.none()

    if user.role == 'building_admin' and user.building:
        daily_logs = DailyLogEntry.objects.filter(building=user.building).order_by('-timestamp')
    elif user.role == 'area_admin' and user.area:
        daily_logs = DailyLogEntry.objects.filter(building__area=user.area).order_by('-timestamp')
    elif user.role == 'super_admin':
        daily_logs = DailyLogEntry.objects.all().order_by('-timestamp')

    context = {
        'daily_logs': daily_logs,
    }
    return render(request, 'users/manage_daily_logs.html', context)


@login_required
def manage_guard_feedback(request):
    user = request.user
    if user.role not in ['building_admin', 'area_admin', 'super_admin']:
        return HttpResponse("Unauthorized", status=403)

    feedback_reports = GuardFeedback.objects.none()

    if user.role == 'building_admin' and user.building:
        feedback_reports = GuardFeedback.objects.filter(guard__building=user.building).order_by('-timestamp')
    elif user.role == 'area_admin' and user.area:
        feedback_reports = GuardFeedback.objects.filter(guard__building__area=user.area).order_by('-timestamp')
    elif user.role == 'super_admin':
        feedback_reports = GuardFeedback.objects.all().order_by('-timestamp')

    context = {
        'feedback_reports': feedback_reports,
    }
    return render(request, 'users/manage_guard_feedback.html', context)

@login_required
def scan_qr_code(request):
    if request.user.role != 'guard':
        return HttpResponse("Unauthorized", status=403)

    return render(request, 'users/scan_qr_code.html')


@login_required
def run_predictive_analysis(request):
    user = request.user
    if user.role != 'super_admin':
        return HttpResponse("Unauthorized", status=403)

    form = PredictiveAnalysisForm()
    analysis_result = None

    if request.method == 'POST':
        form = PredictiveAnalysisForm(request.POST)
        if form.is_valid():
            building = form.cleaned_data['building']

            # --- Predictive Logic ---
            # Analyze incidents and daily logs from the last 7 days
            seven_days_ago = timezone.now() - timedelta(days=7)
            recent_incidents = Incident.objects.filter(reported_by_guard__building=building, timestamp__gte=seven_days_ago).count()
            recent_daily_logs = DailyLogEntry.objects.filter(building=building, timestamp__gte=seven_days_ago).count()

            predicted_threat_level = 'Low'
            recommendations = "No immediate threats detected."

            if recent_incidents > 5:
                predicted_threat_level = 'High'
                recommendations = "High number of incidents in the last week. Recommend increasing guard patrols and reviewing security camera footage."
            elif recent_incidents > 2:
                predicted_threat_level = 'Medium'
                recommendations = "Moderate number of incidents in the last week. Advise guards to be more vigilant."

            # Create the analysis record
            PredictiveAnalysis.objects.create(
                building=building,
                predicted_threat_level=predicted_threat_level,
                recommendations=recommendations
            )

            analysis_result = {
                'building': building.name,
                'threat_level': predicted_threat_level,
                'recommendations': recommendations,
                'recent_incidents': recent_incidents,
            }

    context = {
        'form': form,
        'analysis_result': analysis_result,
        'all_analyses': PredictiveAnalysis.objects.all().order_by('-analysis_time')[:10]
    }
    return render(request, 'users/predictive_analysis.html', context)


@login_required
def run_patrol_optimization(request):
    user = request.user
    if user.role != 'super_admin':
        return HttpResponse("Unauthorized", status=403)

    form = PatrolRouteOptimizationForm()
    optimized_route = None

    if request.method == 'POST':
        form = PatrolRouteOptimizationForm(request.POST)
        if form.is_valid():
            building = form.cleaned_data['building']

            # --- Optimization Logic (Simple Example) ---
            # This logic is rule-based and can be expanded with more complex algorithms.
            # Find areas of recent incidents or high activity
            recent_incidents = Incident.objects.filter(reported_by_guard__building=building).order_by('-timestamp')[:5]
            recent_logs = DailyLogEntry.objects.filter(building=building).order_by('-timestamp')[:10]

            route_points = []
            recommendations = "No specific recommendations. Standard patrol route is sufficient."

            if recent_incidents:
                recommendations = "Prioritize patrol in areas of recent incidents."
                for incident in recent_incidents:
                    route_points.append({
                        'location': incident.location_description,
                        'reason': f"Recent Incident: {incident.get_type_display()}"
                    })

            if recent_logs:
                # Add areas of high activity from daily logs
                for log in recent_logs:
                    route_points.append({
                        'location': log.activity_description,
                        'reason': "Recent Daily Activity Log"
                    })

            # Create the optimized route record
            OptimizedRoute.objects.create(
                building=building,
                route_data=route_points,
                recommendations=recommendations
            )

            optimized_route = {
                'building': building.name,
                'route_points': route_points,
                'recommendations': recommendations,
            }

    context = {
        'form': form,
        'optimized_route': optimized_route,
        'all_optimized_routes': OptimizedRoute.objects.all().order_by('-generated_time')[:10]
    }
    return render(request, 'users/patrol_optimization.html', context)

@login_required
def bi_dashboard(request):
    user = request.user
    if user.role != 'super_admin':
        return HttpResponse("Unauthorized", status=403)

    return render(request, 'users/bi_dashboard.html')