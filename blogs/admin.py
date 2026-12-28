"""Django admin registration.

The admin is used to create the initial two posts (as required by the
assignment) and is a convenient fallback for managing accounts.
"""

from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "date_added")
    list_filter = ("owner", "date_added")
    search_fields = ("title", "text")
    # date_added is filled automatically, so show it but do not let admins fake it.
    readonly_fields = ("date_added",)
    ordering = ("-date_added",)
