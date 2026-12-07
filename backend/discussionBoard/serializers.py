from rest_framework import serializers
from .models import DiscussionPost, DiscussionComment


class DiscussionCommentSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")
    replies = serializers.SerializerMethodField()

    class Meta:
        model = DiscussionComment
        fields = [
            "id",
            "post",
            "author",
            "author_email",
            "parent",
            "body",
            "replies",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "post", "author", "created_at", "updated_at"]

    def get_replies(self, obj):
        return DiscussionCommentSerializer(obj.replies.all(), many=True).data


class DiscussionPostSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")
    comments = serializers.SerializerMethodField()
    upvote_count = serializers.IntegerField(source="upvotes.count", read_only=True)
    has_upvoted = serializers.SerializerMethodField()

    class Meta:
        model = DiscussionPost
        fields = [
            "id",
            "program",
            "author",
            "author_email",
            "title",
            "body",
            "upvote_count",
            "has_upvoted",
            "comments",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at"]

    def get_comments(self, obj):
        top_level_comments = obj.comments.filter(parent__isnull=True)
        return DiscussionCommentSerializer(top_level_comments, many=True).data

    def get_has_upvoted(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.upvotes.filter(id=request.user.id).exists()
        return False
