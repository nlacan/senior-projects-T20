from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from program.models import StudyAbroadProgram
from discussionBoard.models import DiscussionPost, DiscussionComment

class DiscussionBoardTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        # Create two users to test author permissions and upvotes
        self.author = User.objects.create_user(
            email="author@example.com",
            password="TestPassword123!"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="TestPassword123!"
        )

        # Authenticate as the primary author by default
        self.client.force_authenticate(user=self.author)

        self.program = StudyAbroadProgram.objects.create(
            title="Dresden Exchange",
            host_country="Germany",
            host_city="Dresden",
            term="Semester",
            description="Engineering exchange program.",
            majors=["Engineering"]
        )

        self.post = DiscussionPost.objects.create(
            program=self.program,
            author=self.author,
            title="Housing tips for Dresden?",
            body="Where do most exchange students live?"
        )

        self.posts_url = reverse("postListCreate")
        self.post_detail_url = reverse("postDetail", kwargs={"pk": self.post.pk})
        self.upvote_url = reverse("postUpvote", kwargs={"post_id": self.post.pk})
        self.comment_create_url = reverse("commentCreate", kwargs={"post_id": self.post.pk})

    def test_create_post(self):
        payload = {
            "program": self.program.id,
            "title": "Visa timeline question",
            "body": "How early should I apply for a student visa?"
        }
        response = self.client.post(self.posts_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DiscussionPost.objects.count(), 2)
        self.assertEqual(response.data["author_email"], "author@example.com")

    def test_list_posts(self):
        response = self.client.get(self.posts_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Housing tips for Dresden?")

    def test_add_comment_and_nested_reply(self):
        # 1. Add a top-level comment
        comment_res = self.client.post(
            self.comment_create_url,
            {"body": "Check out Studentenwerk dorms!"},
            format="json"
        )
        self.assertEqual(comment_res.status_code, status.HTTP_201_CREATED)
        parent_id = comment_res.data["id"]

        # 2. Add a nested reply to that comment
        self.client.force_authenticate(user=self.other_user)
        reply_res = self.client.post(
            self.comment_create_url,
            {"parent": parent_id, "body": "Thanks, just applied!"},
            format="json"
        )
        self.assertEqual(reply_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(reply_res.data["parent"], parent_id)

        # 3. Verify the reply is nested inside the parent comment when fetching the post
        post_res = self.client.get(self.post_detail_url)
        self.assertEqual(len(post_res.data["comments"]), 1)
        self.assertEqual(len(post_res.data["comments"][0]["replies"]), 1)

    def test_toggle_upvote(self):
        # First POST adds the upvote
        res_add = self.client.post(self.upvote_url)
        self.assertEqual(res_add.status_code, status.HTTP_200_OK)
        self.assertTrue(res_add.data["upvoted"])
        self.assertEqual(res_add.data["upvote_count"], 1)

        # Second POST removes the upvote
        res_remove = self.client.post(self.upvote_url)
        self.assertEqual(res_remove.status_code, status.HTTP_200_OK)
        self.assertFalse(res_remove.data["upvoted"])
        self.assertEqual(res_remove.data["upvote_count"], 0)

    def test_non_author_cannot_edit_or_delete_post(self):
        # Switch authentication to a user who did NOT create the post
        self.client.force_authenticate(user=self.other_user)

        patch_res = self.client.patch(
            self.post_detail_url,
            {"title": "Hacked title"},
            format="json"
        )
        self.assertEqual(patch_res.status_code, status.HTTP_403_FORBIDDEN)

        delete_res = self.client.delete(self.post_detail_url)
        self.assertEqual(delete_res.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_edit_and_delete_own_post(self):
        patch_res = self.client.patch(
            self.post_detail_url,
            {"title": "Updated housing tips"},
            format="json"
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["title"], "Updated housing tips")

        delete_res = self.client.delete(self.post_detail_url)
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(DiscussionPost.objects.count(), 0)
