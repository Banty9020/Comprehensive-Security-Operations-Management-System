# chatbot/urls.py

from django.urls import path
from .api_views import ChatbotAPIView

urlpatterns = [
    path('chat/', ChatbotAPIView.as_view(), name='chatbot_api'),
]