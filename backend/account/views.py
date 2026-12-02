from django.http import Http404
from django.contrib.auth import get_user_model
from rest_framework import generics
from .serializers import UserSerializer, StudentProfileSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import StudentProfile
from rest_framework.exceptions import ValidationError
from django.db import transaction, IntegrityError

User = get_user_model()

class UserRegisterView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

class UserDetailView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated] 

    def get_object(self):
        return self.request.user

class StudentProfileCreateView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = StudentProfileSerializer

    @transaction.atomic
    def perform_create(self, serializer):
        if StudentProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError({"detail": "A student profile already exists for this user."})
        try:
            serializer.save(user=self.request.user)
        except IntegrityError:
            raise ValidationError({"detail": "A student profile already exists for this user."})

class StudentProfileRetrieveUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = StudentProfileSerializer

    def get_object(self):
        try:
            return StudentProfile.objects.select_related("user").get(user=self.request.user)
        except StudentProfile.DoesNotExist:
            raise Http404("Student profile not found.")
 