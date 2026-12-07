# program/urls.py
from django.urls import path
from . import views


urlpatterns = [
    # --- Discussion Board ---
    path("posts", views.DiscussionPostListCreateView.as_view(), name="postListCreate"),
    path("posts/<int:pk>", views.DiscussionPostDetailView.as_view(), name="postDetail"),
    path("posts/<int:post_id>/upvote", views.DiscussionPostUpvoteView.as_view(), name="postUpvote"),
    path("posts/<int:post_id>/comments", views.DiscussionCommentCreateView.as_view(), name="commentCreate"),
    path("comments/<int:pk>", views.DiscussionCommentDetailView.as_view(), name="commentDetail"),
]
