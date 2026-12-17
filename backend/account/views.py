from django.http import Http404
from django.contrib.auth import get_user_model, authenticate, login
from rest_framework import generics, status
from .serializers import UserSerializer, StudentProfileSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import StudentProfile
from rest_framework.exceptions import ValidationError
from django.db import transaction, IntegrityError
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from program.models import StudyAbroadProgram
from program.serializers import ProgramSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class TokenAndSessionLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        user = authenticate(request, email=email, password=password)
        if not user:
            return Response({"detail": "Invalid credentials"}, status=401)

        login(request, user)

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })

class UserRegisterView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    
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


class WishlistItemView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_profile(self, user):
        return get_object_or_404(
            StudentProfile.objects.select_related("user", "favorite_program").prefetch_related(
                "wishlist_programs",
            ),
            user=user,
        )

    def post(self, request, program_id):
        profile = self._get_profile(request.user)
        program = get_object_or_404(StudyAbroadProgram, pk=program_id)
        profile.wishlist_programs.add(program)
        serializer = StudentProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, program_id):
        profile = self._get_profile(request.user)
        program = get_object_or_404(StudyAbroadProgram, pk=program_id)
        profile.wishlist_programs.remove(program)
        serializer = StudentProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

class WishlistListView(generics.ListAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        profile = get_object_or_404(
            StudentProfile.objects.select_related("user", "favorite_program").prefetch_related(
                "wishlist_programs",
            ),
            user=self.request.user,
        )
        return profile.wishlist_programs.all()