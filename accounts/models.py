import uuid

from django.conf import settings
from django.db import models


def avatar_upload_path(instance, filename):
    """Each user gets their own folder; the random name avoids clashes and
    stops the browser serving a stale cached image after a replacement."""
    return f"avatars/user_{instance.user_id}/{uuid.uuid4().hex}.jpg"


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True)
    bio = models.TextField(max_length=300, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def initials(self):
        return (self.user.username[:2] or "?").upper()

    def set_avatar(self, content_file):
        """Save a new avatar, then delete the previous file from disk."""
        old_name = self.avatar.name if self.avatar else None
        self.avatar.save("avatar.jpg", content_file, save=False)
        self.save()
        if old_name:
            self.avatar.storage.delete(old_name)

    def remove_avatar(self):
        if self.avatar:
            self.avatar.delete(save=False)  # deletes the file from disk
            self.avatar = None
            self.save()
