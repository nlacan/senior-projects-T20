from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from program.models import StudyAbroadProgram
from .models import DiscussionComment, DiscussionPost


def _build_comment_tree(comments):
    """Attach nested child replies to each parent comment."""
    by_id = {}
    roots = []

    for comment in comments:
        comment.nested_replies = []
        by_id[comment.id] = comment

    for comment in comments:
        if comment.parent_id and comment.parent_id in by_id:
            by_id[comment.parent_id].nested_replies.append(comment)
        else:
            roots.append(comment)

    return roots


@login_required(login_url="login")
def discussion_board_view(request):
    reply_to_id = request.GET.get("reply_to")
    reply_to_int = int(reply_to_id) if reply_to_id and reply_to_id.isdigit() else None

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_post":
            program_id = request.POST.get("program")
            title = request.POST.get("title", "").strip()
            body = request.POST.get("body", "").strip()

            if title and body and program_id:
                program = get_object_or_404(StudyAbroadProgram, pk=program_id)
                DiscussionPost.objects.create(
                    author=request.user,
                    program=program,
                    title=title,
                    body=body,
                )
                messages.success(request, "Post published!")
            else:
                messages.error(request, "Please select a program and enter both a title and message.")

        elif action == "upvote":
            post = get_object_or_404(DiscussionPost, pk=request.POST.get("post_id"))
            if hasattr(post, "upvotes"):
                if post.upvotes.filter(pk=request.user.pk).exists():
                    post.upvotes.remove(request.user)
                else:
                    post.upvotes.add(request.user)

        elif action == "comment":
            post = get_object_or_404(DiscussionPost, pk=request.POST.get("post_id"))
            body = request.POST.get("body", "").strip()
            parent_id = request.POST.get("parent_id", "").strip()

            if body:
                parent_comment = None
                if parent_id.isdigit():
                    parent_comment = get_object_or_404(DiscussionComment, pk=int(parent_id), post=post)

                DiscussionComment.objects.create(
                    post=post,
                    author=request.user,
                    parent=parent_comment,
                    body=body,
                )
                messages.success(request, "Comment added.")

        return redirect("discussionBoard")

    programs = StudyAbroadProgram.objects.order_by("title")
    posts = list(
        DiscussionPost.objects.select_related("author", "program")
        .prefetch_related("comments__author")
        .order_by("-created_at")
    )

    for post in posts:
        if hasattr(post, "upvotes"):
            post.has_upvoted = post.upvotes.filter(pk=request.user.pk).exists()
            post.total_upvotes = post.upvotes.count()
        else:
            post.has_upvoted = False
            post.total_upvotes = 0

        ordered_comments = sorted(post.comments.all(), key=lambda c: c.created_at)
        post.comment_tree = _build_comment_tree(ordered_comments)

    return render(
        request,
        "discussionBoard/discussion_board.html",
        {
            "posts": posts,
            "programs": programs,
            "reply_to": reply_to_int,
        },
    )
