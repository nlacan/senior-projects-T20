from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, BasePermission, SAFE_METHODS

from rest_framework.response import Response
from rest_framework.views import APIView

from .models import  DiscussionPost, DiscussionComment
from .serializers import (DiscussionPostSerializer,DiscussionCommentSerializer)

class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.author == request.user

class DiscussionPostListCreateView(generics.ListCreateAPIView):
    queryset = (
        DiscussionPost.objects.select_related("author", "program")
        .prefetch_related("upvotes", "comments__author", "comments__replies__author")
    )
    serializer_class = DiscussionPostSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class DiscussionPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = (
        DiscussionPost.objects.select_related("author", "program")
        .prefetch_related("upvotes", "comments__author", "comments__replies__author")
    )
    serializer_class = DiscussionPostSerializer
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]


class DiscussionCommentCreateView(generics.CreateAPIView):
    serializer_class = DiscussionCommentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        post = get_object_or_404(DiscussionPost, pk=self.kwargs["post_id"])
        serializer.save(author=self.request.user, post=post)


class DiscussionCommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DiscussionComment.objects.select_related("author")
    serializer_class = DiscussionCommentSerializer
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]


class DiscussionPostUpvoteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        post = get_object_or_404(DiscussionPost, pk=post_id)
        if post.upvotes.filter(id=request.user.id).exists():
            post.upvotes.remove(request.user)
            upvoted = False
        else:
            post.upvotes.add(request.user)
            upvoted = True

        return Response(
            {"upvoted": upvoted, "upvote_count": post.upvotes.count()},
            status=status.HTTP_200_OK,
        )
