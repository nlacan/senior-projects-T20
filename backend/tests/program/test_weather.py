from unittest.mock import patch
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from program.models import StudyAbroadProgram


class ProgramWeatherTests(APITestCase):
    def setUp(self):
        # Include the 'program:' namespace from your urls.py
        self.weatherURL = reverse('programWeather')

        self.user = get_user_model().objects.create_user(
            email="programtest@example.com",
            password="TestPassword123!"
        )
        # Authenticate requests since ProgramWeatherView requires IsAuthenticated
        self.client.force_authenticate(user=self.user)

        self.program = StudyAbroadProgram.objects.create(
            title="Dresden Exchange",
            host_country="Germany",
            host_city="Dresden",
            term="Semester",
            description="Engineering exchange program.",
            majors=["Engineering"]
        )

    @patch("program.views.fetch_weather")
    def test_get_weather_success(self, mock_fetch_weather):
        # Mock the external weather API response
        mock_fetch_weather.return_value = {
            "temperature": 18.5,
            "windspeed": 10.2,
            "weathercode": 1
        }

        location = f"{self.program.host_city}, {self.program.host_country}"
        response = self.client.get(self.weatherURL, {"location": location})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["location"], "Dresden, Germany")
        self.assertEqual(response.data["weather"]["temperature"], 18.5)
        mock_fetch_weather.assert_called_once_with("Dresden, Germany")

    def test_get_weather_missing_location(self):
        # Calling the endpoint without ?location=... should return 400 Bad Request
        response = self.client.get(self.weatherURL)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    @patch("program.views.fetch_weather")
    def test_get_weather_location_not_found(self, mock_fetch_weather):
        # Simulate fetch_weather returning None for an invalid city
        mock_fetch_weather.return_value = None

        response = self.client.get(self.weatherURL, {"location": "FakeCityXYZ"})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("error", response.data)
