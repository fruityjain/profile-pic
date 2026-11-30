from django.contrib.auth import get_user_model
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=get_user_model())
def create_profile(sender, instance, created, **kwargs):
    """Every new user automatically gets an (empty) profile."""
    if created:
        Profile.objects.get_or_create(user=instance)


@receiver(post_delete, sender=Profile)
def delete_avatar_file(sender, instance, **kwargs):
    """When a profile is deleted (e.g. the user is deleted), remove its image file."""
    if instance.avatar:
        instance.avatar.delete(save=False)
