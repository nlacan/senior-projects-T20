from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from .serializers import ProgramSerializer
from .models import StudyAbroadProgram
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .utili import fetch_weather

class programGetCatalogView(generics.ListAPIView):
    queryset = StudyAbroadProgram.objects.all()
    serializer_class = ProgramSerializer

class programAddCatalogView(generics.CreateAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 

    def get_object(self):
        return self.request.user



class ProgramWeatherView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        program = None

        if pk is not None:
            program = get_object_or_404(StudyAbroadProgram, pk=pk)
            city = program.host_city
            country = program.host_country
            lookup_location = f"{city}, {country}"
        else:
            location = request.query_params.get("location")
            if not location:
                return Response(
                    {"error": "Provide a program ID or a 'location' query parameter."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            parts = [part.strip() for part in location.split(",", 1)]
            city = parts[0]
            country = parts[1] if len(parts) > 1 else ""

            program = StudyAbroadProgram.objects.filter(
                host_city__iexact=city
            ).first()
            if not program:
                return Response(
                    {"error": f"No study abroad program found for '{location}'."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            city = program.host_city
            country = program.host_country
            lookup_location = f"{city}, {country}"

        weather_data = fetch_weather(lookup_location)

        if not weather_data:
            return Response(
                {"error": f"Could not find weather for '{lookup_location}'."},
                status=status.HTTP_404_NOT_FOUND,
            )

        payload = {
            "program_id": program.id if program else None,
            "city": city,
            "country": country,
            "temperature": weather_data.get("temperature"),
            "feels_like": weather_data.get(
                "feels_like", weather_data.get("temperature")
            ),
            "unit": weather_data.get("unit", "F"),
            "humidity": weather_data.get("humidity"),
            "wind_speed": weather_data.get(
                "wind_speed", weather_data.get("windspeed")
            ),
        }

        return Response(payload, status=status.HTTP_200_OK)
