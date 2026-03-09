# models.py

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Use a single, non-symmetrical ManyToManyField for following.
    # The reverse relationship is automatically named "followers".
    following = models.ManyToManyField(
        "self",
        symmetrical=False,
        related_name="followers",
        blank=True
    )

    @property
    def followers_count(self):
        return self.followers.count()

    @property
    def following_count(self):
        return self.following.count()

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posts"
    )
    likers = models.ManyToManyField(
        User,
        related_name="liked_posts",
        blank=True
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author}: {self.title}"

    # likes_count property can remain but for efficiency,
    # it is better to annotate in the view.
    @property
    def likes_count(self):
        return self.likers.count()