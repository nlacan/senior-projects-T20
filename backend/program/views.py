from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from .serializers import ProgramSerializer
from .models import StudyAbroadProgram
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .utils import fetch_weather

class programGetCatalogView(generics.ListAPIView):
    queryset = StudyAbroadProgram.objects.all()
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 


class programAddCatalogView(generics.CreateAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 


class ProgramWeatherView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Reads ?location=Dresden from the URL query string
        location = request.query_params.get("location")

        if not location:
            return Response(
                {"error": "Please provide a 'location' query parameter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        weather_data = fetch_weather(location)

        if not weather_data:
            return Response(
                {"error": f"Could not find weather for '{location}'."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {"location": location, "weather": weather_data},
            status=status.HTTP_200_OK
        )