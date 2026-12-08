from django.contrib import admin
from .models import DiscussionComment, DiscussionPost

# Define UI Structure to display DiscussionComment in admin interface
class DiscussionCommentInline(admin.TabularInline):
  model = DiscussionComment
  extra = 0  # Prevents blank empty comment forms
  fields = ('author', 'parent', 'body', 'created_at')
  readonly_fields = ('created_at',)
  autocomplete_fields = ('author', 'parent')

# Register the DiscussionPost model with the admin site
@admin.register(DiscussionPost)
class DiscussionPostAdmin(admin.ModelAdmin):
  list_display = (
      'title',
      'program',
      'author',
      'upvote_count',
      'comment_count',
      'created_at',
  )
  list_filter = ('program', 'created_at')
  search_fields = ('title', 'body', 'author__email', 'program__name')
  readonly_fields = ('created_at', 'updated_at')
  autocomplete_fields = ('program', 'author')
  filter_horizontal = (
      'upvotes',
  )  # Gives a clean two-box selector for ManyToMany upvotes
  inlines = (DiscussionCommentInline,)

  # Create Methods to display upvote and comment counts in the admin interface
  @admin.display(description='Upvotes')
  def upvote_count(self, obj):
    return obj.upvotes.count()

  @admin.display(description='Comments')
  def comment_count(self, obj):
    return obj.comments.count()

# Register the DiscussionComment model with the admin site
@admin.register(DiscussionComment)
class DiscussionCommentAdmin(admin.ModelAdmin):
  list_display = (
      'short_body',
      'post',
      'author',
      'is_reply',
      'created_at',
  )
  list_filter = ('created_at',)
  search_fields = ('body', 'author__email', 'post__title')
  readonly_fields = ('created_at', 'updated_at')
  autocomplete_fields = ('post', 'author', 'parent')

  # Create Methods to display comment preview and reply status
  @admin.display(description='Comment')
  def short_body(self, obj):
    return obj.body[:60] + '...' if len(obj.body) > 60 else obj.body

  # Create Method to display whether a comment is a reply or not
  @admin.display(boolean=True, description='Reply?')
  def is_reply(self, obj):
    return obj.parent is not None
