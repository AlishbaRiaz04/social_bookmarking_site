
from django.db import models
from django.db.models.functions import Lower

from django.conf import settings


class Bookmark(models.Model):
    user=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",

    )
    title=models.CharField(max_length=200)
    url=models.URLField(max_length=400)
    description=models.TextField(blank=True)
    is_public=models.BooleanField(default=False)
    tags=models.ManyToManyField(
        "Tag",
        blank=True,
        related_name="bookmarks",
    )
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    class Meta:
        constraints=[
            models.UniqueConstraint(
                fields=["user", "url"],
                name="unique_bookmark_per_user",
            )
        ]

    def __str__(self):
        return self.title

class Tag(models.Model):
    name=models.CharField(max_length=100)

    class Meta:
        constraints=[
            models.UniqueConstraint(
                Lower("name"),
                name="unique_tag_name_ci",
            )
        ]

    def __str__(self):
        return self.name


class Profile(models.Model):
    user=models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    following=models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="followers",
    )

    def __str__(self):
        return f"{self.user.username}'s profile"

