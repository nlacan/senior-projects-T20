from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from account.models import StudentProfile
from program.models import StudyAbroadProgram

User = get_user_model()

class PureDjangoViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="ada@wong.com",
            password="strongpassword123",
            first_name="Ada",
            last_name="Wong",
        )
        self.program = StudyAbroadProgram.objects.create(
            title="Tokyo Tech Exchange",
            host_city="Tokyo",
            host_country="Japan",
            term="Fall 2027",
            tuition_cost=12000,
        )
        profile, _ = StudentProfile.objects.get_or_create(user=self.user)
        profile.favorite_program = self.program
        profile.save()

    def test_public_pages_load(self):
        for url_name in ["home", "login", "register"]:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)

    @patch("program.views.fetch_weather", return_value={"temperature": 61, "unit": "F", "humidity": 55})
    def test_authenticated_pages_load(self, _mock_weather):
        self.client.force_login(self.user)
        for url_name in [
            "dashboard",
            "create_profile",
            "export_pdf",
            "programList",
            "programComparePage",
            "packingList",
            "budgetCalculator",
            "scholarshipMatcher",
            "discussionBoard",
            "book_appointment",
        ]:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200, f"Failed on {url_name}")