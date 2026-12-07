from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from program.models import StudyAbroadProgram
from django.urls import reverse


class ProgramTests(APITestCase):

    #creates temporary data for testing
    def setUp(self):
        self.programURL = reverse('programList')

        self.user = get_user_model().objects.create_user(
            email="programtest@example.com",
            password="TestPassword123!"
        )


        self.program = StudyAbroadProgram.objects.create(
            title="Dresden Exchange",
            host_country="Germany",
            host_city="Dresden",
            term="Semester",
            description="Engineering exchange program.",
            majors=["Engineering"]
        )

    #tests if a logged in user can retrieve programs
    def test_get_programs(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.programURL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["title"], "Dresden Exchange")

    #tests if users must be logged in
    def test_unauthenticated_user(self):
        response = self.client.get(self.programURL)

        self.assertEqual(response.status_code, 401)

    #tests if programs can have unknown costs
    def test_unknown_cost(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.programURL)

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()[0]["tuition_cost"])
        print(response.json())