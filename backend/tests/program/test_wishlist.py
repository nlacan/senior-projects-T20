from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from program.models import StudyAbroadProgram
from account.models import StudentProfile

User = get_user_model()


class WishlistAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="student1",
            password="strong-password-123",
        )
        self.profile = StudentProfile.objects.create(
            user=self.user,
            major="Computer Science and Engineering",
        )

        self.program_1 = StudyAbroadProgram.objects.create(
            title="Dresden Technical Exchange",
            host_city="Dresden",
            host_country="Germany",
        )
        self.program_2 = StudyAbroadProgram.objects.create(
            title="Kyoto Informatics Semester",
            host_city="Kyoto",
            host_country="Japan",
        )

        self.list_url = reverse("wishlist-list")
        self.client.force_authenticate(user=self.user)

    def _item_url(self, program_id):
        return reverse("wishlist-item", kwargs={"program_id": program_id})

    def test_get_wishlist_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )

    def test_get_wishlist_returns_empty_list_initially(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_post_adds_program_to_wishlist_and_returns_profile(self):
        response = self.client.post(self._item_url(self.program_1.id))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        wishlist_ids = [item["id"] for item in response.data["wishlist_programs"]]
        self.assertIn(self.program_1.id, wishlist_ids)
        self.assertTrue(
            self.profile.wishlist_programs.filter(pk=self.program_1.pk).exists()
        )

    def test_post_is_idempotent_when_program_already_wishlisted(self):
        self.profile.wishlist_programs.add(self.program_1)

        response = self.client.post(self._item_url(self.program_1.id))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        wishlist_ids = [item["id"] for item in response.data["wishlist_programs"]]
        self.assertEqual(wishlist_ids.count(self.program_1.id), 1)
        self.assertEqual(self.profile.wishlist_programs.count(), 1)

    def test_get_wishlist_returns_wishlisted_programs(self):
        self.profile.wishlist_programs.add(self.program_1, self.program_2)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned_ids = {item["id"] for item in response.data}
        self.assertEqual(returned_ids, {self.program_1.id, self.program_2.id})

    def test_delete_removes_program_from_wishlist(self):
          self.profile.wishlist_programs.add(self.program_1, self.program_2)
  
          response = self.client.delete(self._item_url(self.program_1.id))
  
          self.assertEqual(response.status_code, status.HTTP_200_OK)
          self.assertNotEqual(self.program_1.id, response.data["wishlist_programs"][0]['id'])
          self.assertEqual(self.program_2.id, response.data["wishlist_programs"][0]['id'])
          self.assertFalse(
              self.profile.wishlist_programs.filter(pk=self.program_1.pk).exists()
          )

    def test_post_unknown_program_returns_404(self):
        response = self.client.post(self._item_url(999999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_unknown_program_returns_404(self):
        response = self.client.delete(self._item_url(999999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)