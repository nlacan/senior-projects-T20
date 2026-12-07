from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import NoReverseMatch, reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from account.models import StudentProfile
from program.models import StudyAbroadProgram

User = get_user_model()


class StudentProfileAPITests(APITestCase):
    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            email="student@unr.edu",
            password="strongpassword123",
            first_name="InitialFirst",
            last_name="InitialLast",
        )

        self.other_user = User.objects.create_user(
            email="other@unr.edu",
            password="strongpassword123",
            first_name="Other",
            last_name="Student",
        )

        self.program = StudyAbroadProgram.objects.create(
            title="Semester in Madrid",
            host_country="Spain",
            host_city="Madrid",
            university_name="Universidad Complutense de Madrid",
            term="Fall 2027",
            tuition_cost=Decimal("12000.00"),
            application_deadline=date(2027, 3, 15),
            description="Study abroad program in Madrid.",
        )

        self.second_program = StudyAbroadProgram.objects.create(
            title="Tokyo Tech Exchange",
            host_country="Japan",
            host_city="Tokyo",
            university_name="Institute of Science Tokyo",
            term="Fall 2027",
            tuition_cost=Decimal("11000.00"),
            application_deadline=date(2027, 4, 1),
            description="Exchange program in Tokyo.",
        )

        self.create_url = reverse("create_student_profile")
        self.profile_url = reverse("profile")

        # Authenticate via SimpleJWT token endpoint
        token_res = self.client.post(
            reverse("get_token"),
            {"email": "student@unr.edu", "password": "strongpassword123"},
            format="json",
        )

        self.assertEqual(token_res.status_code, status.HTTP_200_OK)
        access_token = token_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    def test_create_student_profile_and_sync_user_name(self):
        payload = {
            "first_name": "UpdatedFirst",
            "last_name": "UpdatedLast",
            "major": "Computer Science and Engineering",
            "favorite_program": self.program.id,
            "wishlist_programs": [self.program.id, self.second_program.id],
            "preferences": {"theme": "dark"},
        }

        response = self.client.post(self.create_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["first_name"], "UpdatedFirst")
        self.assertEqual(response.data["last_name"], "UpdatedLast")
        self.assertEqual(response.data["major"], "Computer Science and Engineering")
        self.assertEqual(response.data["favorite_program"]["id"], self.program.id)
        self.assertEqual(
            [item["id"] for item in response.data["wishlist_programs"]],
            [self.program.id, self.second_program.id],
        )
        self.assertEqual(response.data["preferences"], {"theme": "dark"})

        # Verify User row was updated in DB
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "UpdatedFirst")
        self.assertEqual(self.user.last_name, "UpdatedLast")

    def test_create_student_profile_with_null_preferences_uses_default(self):
        payload = {
            "major": "Computer Science",
            "preferences": None,
        }

        response = self.client.post(self.create_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["preferences"], {})
        self.assertEqual(response.data["wishlist_programs"], [])

    def test_cannot_create_duplicate_student_profile(self):
        StudentProfile.objects.create(user=self.user, major="CSE")

        response = self.client.post(
            self.create_url,
            {"major": "Electrical Engineering"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(StudentProfile.objects.filter(user=self.user).count(), 1)

    def test_get_student_profile_returns_profile_and_user_names(self):
        profile = StudentProfile.objects.create(
            user=self.user,
            major="CSE",
            favorite_program=self.program,
            preferences={"notifications": True},
        )
        profile.wishlist_programs.add(self.program, self.second_program)

        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], profile.id)
        self.assertEqual(response.data["first_name"], "InitialFirst")
        self.assertEqual(response.data["last_name"], "InitialLast")
        self.assertEqual(response.data["major"], "CSE")
        self.assertEqual(response.data["favorite_program"]["id"], self.program.id)
        self.assertEqual(
            {item["id"] for item in response.data["wishlist_programs"]},
            {self.program.id, self.second_program.id},
        )
        self.assertEqual(response.data["preferences"], {"notifications": True})

    def test_get_student_profile_404_when_missing(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_student_profile_partial_update(self):
        profile = StudentProfile.objects.create(
            user=self.user,
            major="CSE",
            preferences={"theme": "light", "language": "en"},
        )
        profile.wishlist_programs.add(self.program, self.second_program)

        response = self.client.patch(
            self.profile_url,
            {
                "first_name": "PatchedName",
                "preferences": None,
                "wishlist_programs": [self.second_program.id],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "PatchedName")
        self.assertEqual(response.data["last_name"], "InitialLast")
        self.assertEqual(response.data["major"], "CSE")
        self.assertEqual(response.data["preferences"], {})
        self.assertEqual(
            [item["id"] for item in response.data["wishlist_programs"]],
            [self.second_program.id],
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "PatchedName")

    def test_wishlist_add_and_remove_single_program(self):
        profile = StudentProfile.objects.create(user=self.user, major="CSE")
        try:
            add_url = reverse("wishlist-item", kwargs={"program_id": self.program.id})
            remove_url = reverse("wishlist-item", kwargs={"program_id": self.program.id})
        except NoReverseMatch:
            self.skipTest("Configure the wishlist item URL name in urls.py to run this test.")

        add_res = self.client.post(add_url, format="json")
        self.assertEqual(add_res.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item["id"] for item in add_res.data["wishlist_programs"]],
            [self.program.id],
        )
        self.assertTrue(profile.wishlist_programs.filter(pk=self.program.id).exists())

        remove_res = self.client.delete(remove_url)
        self.assertEqual(remove_res.status_code, status.HTTP_200_OK)
        self.assertEqual(remove_res.data["wishlist_programs"], [])
        self.assertFalse(profile.wishlist_programs.filter(pk=self.program.id).exists())

    def test_put_student_profile_full_update(self):
        StudentProfile.objects.create(
            user=self.user,
            major="Old Major",
            preferences={"old": True},
        )

        payload = {
            "first_name": "FullFirst",
            "last_name": "FullLast",
            "major": "New Major",
            "favorite_program": self.program.id,
            "wishlist_programs": [self.second_program.id],
            "preferences": {"new": True},
        }

        response = self.client.put(self.profile_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "FullFirst")
        self.assertEqual(response.data["last_name"], "FullLast")
        self.assertEqual(response.data["major"], "New Major")
        self.assertEqual(response.data["favorite_program"]["id"], self.program.id)
        self.assertEqual(
            [item["id"] for item in response.data["wishlist_programs"]],
            [self.second_program.id],
        )
        self.assertEqual(response.data["preferences"], {"new": True})

    def test_unauthenticated_request_rejected(self):
        self.client.credentials()  # Clear Authorization header
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)