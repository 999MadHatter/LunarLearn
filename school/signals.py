from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create a Profile when a new User is created.
    If the user already exists, just make sure a profile is present.
    """
    if created:
        Profile.objects.create(user=instance)
    else:
        # Ensure profile exists (e.g. for users created before this signal)
        Profile.objects.get_or_create(user=instance)
