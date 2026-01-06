# security_guard_project/urls.py

from django.contrib import admin
from django.urls import path, include
from users import views as user_views
from buildings_management import views as building_views
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.views.i18n import set_language
from . import views

urlpatterns = [
    path('i18n/', set_language, name='set_language'),
]

urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/signup/', user_views.signup, name='signup'),
    path('dashboard/', user_views.dashboard, name='dashboard'),
    path('guard-map/', user_views.guard_map_view, name='guard_map'),
    path('messages/', user_views.conversation_list, name='conversation_list'),
    path('messages/<int:conversation_id>/', user_views.conversation_detail, name='conversation_detail'),
    path('preregister-visitor/', building_views.pre_register_visitor, name='pre_register_visitor'),
    path('trigger-alert/', user_views.trigger_emergency_alert, name='trigger_emergency_alert'),
    path('guard/check-in-out/', user_views.guard_check_in_out, name='guard_check_in_out'),
    path('handover-form/<int:shift_id>/', user_views.handover_form, name='handover_form'),
    path('handover-log/', user_views.view_handover, name='view_handover'),
    path('training-resources/', user_views.training_and_resources, name='training_and_resources'),
    path('manage-incidents/', user_views.manage_incidents, name='manage_incidents'),
    path('manage-incidents/<int:incident_id>/', user_views.incident_detail, name='incident_detail'),
    path('manage-attendance/', user_views.manage_attendance, name='manage_attendance'),
    path('manage-feedback/', user_views.manage_feedback, name='manage_feedback'),
    path('manage-guard-feedback/', user_views.manage_guard_feedback, name='manage_guard_feedback'),
    path('manage-assets/', user_views.manage_assets, name='manage_assets'),
    path('manage-daily-logs/', user_views.manage_daily_logs, name='manage_daily_logs'),
    path('scan-qr-code/', user_views.scan_qr_code, name='scan_qr_code'),
    path('submit-feedback/', user_views.submit_feedback, name='submit_feedback'),
    path('visitor-check-in/', user_views.visitor_check_in, name='visitor_check_in'),
    path('visitor-check-in/process/<int:visitor_id>/', user_views.process_check_in, name='process_check_in'),
    path('manage-alerts/', user_views.manage_alerts, name='manage_alerts'), # This line was likely missing

    path('users/', include(('users.urls', 'users'), namespace='users')),
    path('chatbot/', include(('chatbot.urls', 'chatbot'), namespace='chatbot')),
    path('entries/', include(('entries.urls', 'entries'), namespace='entries')),
    path('predictive-analysis/', user_views.run_predictive_analysis, name='predictive_analysis'),
    path('patrol-optimization/', user_views.run_patrol_optimization, name='patrol_optimization'),
    path('bi-dashboard/', user_views.bi_dashboard, name='bi_dashboard'),
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)