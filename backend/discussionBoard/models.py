from django.db import models

from django.conf import settings
from django.db import models
from program.models import StudyAbroadProgram 


class DiscussionPost(models.Model):
    program = models.ForeignKey(
        StudyAbroadProgram,
        on_delete=models.CASCADE,
        related_name="discussion_posts",
        null=True,
        blank=False,  # Do not allow general posts not tied to a single program
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="discussion_posts",
    )
    title = models.CharField(max_length=255)
    body = models.TextField()
    upvotes = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="upvoted_posts",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]  # Newest posts appear first

    def __str__(self):
        return f"{self.title} by {self.author}"


class DiscussionComment(models.Model):
    post = models.ForeignKey(
        DiscussionPost,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="discussion_comments",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="replies",
        null=True,
        blank=True,  # Null = top-level comment; set = reply to another comment
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]  # Oldest comments appear first (chronological thread)

    def __str__(self):
        return f"Comment by {self.author} on {self.post.title}"
