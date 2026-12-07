import datetime
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from program.models import StudyAbroadProgram


class ProgramWeatherTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="programtest@example.com",
            password="TestPassword123!",
        )
        self.client.force_authenticate(user=self.user)

        self.program = StudyAbroadProgram.objects.create(
            title="Dresden Exchange",
            host_country="Germany",
            host_city="Dresden",
            university_name="TU Dresden",
            term="Fall 2027",
            tuition_cost=Decimal("9500.00"),
            description="Engineering exchange program.",
        )
        self.weather_url = reverse("programWeather", kwargs={"pk": self.program.pk})




    @patch("program.views.fetch_weather")
    def test_get_program_weather_payload_success(self, mock_fetch_weather):
        mock_fetch_weather.return_value = {
            "temperature": 65.3,
            "feels_like": 64.0,
            "unit": "F",
            "humidity": 48,
            "wind_speed": 6.2,
        }

        response = self.client.get(self.weather_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "program_id": self.program.id,
                "city": "Dresden",
                "country": "Germany",
                "temperature": 65.3,
                "feels_like": 64.0,
                "unit": "F",
                "humidity": 48,
                "wind_speed": 6.2,
            },
        )
        mock_fetch_weather.assert_called_once_with("Dresden, Germany")
        
    @patch("program.views.fetch_weather")
    def test_get_program_weather_city_not_found(self, mock_fetch_weather):
        mock_fetch_weather.return_value = None

        response = self.client.get(self.weather_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("error", response.data)

    def test_get_program_weather_program_not_found(self):
        missing_url = reverse("programWeather", kwargs={"pk": 99999})
        response = self.client.get(missing_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_program_weather_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.weather_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)