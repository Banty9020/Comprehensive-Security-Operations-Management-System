# chatbot/api_views.py

import google.generativeai as genai
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from users.models import CustomUser, GuardProfile
from django.db.models import Q
from google.api_core.exceptions import InvalidArgument, NotFound, FailedPrecondition

# Configure the API key
genai.configure(api_key=settings.GEMINI_API_KEY)

# Use a more stable model and add error handling for model loading
try:
    model = genai.GenerativeModel('gemini-1.5-flash')
except (NotFound, InvalidArgument) as e:
    print(f"Failed to load model: {e}")
    model = None

class ChatbotAPIView(APIView):
    def post(self, request, *args, **kwargs):
        if not model:
            return Response({'response': 'Chatbot is currently unavailable due to an API configuration issue.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        user_query = request.data.get('query')
        if not user_query:
            return Response({'error': 'No query provided'}, status=status.HTTP_400_BAD_REQUEST)

        context_message = ""
        user = request.user
        if user.is_authenticated:
            if user.role == 'resident' and user.building:
                try:
                    guard_user = CustomUser.objects.filter(Q(role='guard') & Q(building=user.building)).first()
                    if guard_user:
                        guard_profile = GuardProfile.objects.get(user=guard_user)
                        context_message = (
                            f"User is a resident in building {user.building.name}. "
                            f"The assigned watchman's name is {guard_user.first_name} {guard_user.last_name}. "
                            f"His experience is {guard_profile.experience} and his qualification is {guard_profile.qualification}. "
                            f"His origin is {guard_profile.origin}. "
                            "Answer questions about the watchman using this information, but be concise and friendly."
                        )
                except (GuardProfile.DoesNotExist, CustomUser.DoesNotExist) as e:
                    print(f"Chatbot context error: {e}")
        
        full_query = context_message + " " + user_query
        
        try:
            response = model.generate_content(full_query)
            ai_response = response.text if response.text else "I'm sorry, I couldn't generate a response."
            return Response({'response': ai_response})
        except (InvalidArgument, FailedPrecondition) as e:
            print(f"Gemini API error (InvalidArgument/FailedPrecondition): {e}")
            return Response({'response': 'I\'m sorry, that query is invalid or unsafe.'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print(f"Unexpected Chatbot error: {e}")
            return Response({'error': 'An unexpected server error occurred.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)