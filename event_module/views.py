from celery.worker.control import active
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Event, EventRegistration
from .serializers import (
    UserRegisterSerializer,
    EventRegistrationSerializer, UserProfileSerializer, EventMiniSerializer
)
from .permissions import IsAdmin



class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)

        return Response({
            "user": serializer.data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }, status=status.HTTP_201_CREATED)


class EventListCreateView(generics.ListCreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventMiniSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, active=True)



class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventMiniSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAdmin()]


class RegisterEventView(APIView):
    def post(self, request, event_id):
        try:
            event = Event.objects.get(id=event_id)

            if event.registrations.count() >= event.capacity:
                return Response({"error": "Event is full"}, status=400)

            registration, created = EventRegistration.objects.get_or_create(
                user=request.user,
                event=event
            )

            if not created:
                return Response({"error": "Already registered"}, status=400)

            return Response({"message": "Registered successfully"})
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class MyEventsView(generics.ListAPIView):
    serializer_class = EventRegistrationSerializer

    def get_queryset(self):
        return (
            EventRegistration.objects
            .filter(user=self.request.user)
            .select_related('event')
        )



class UserProfileView(RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
