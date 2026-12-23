
from django.conf import settings
from django.db import migrations


def create_missing_profiles(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Profile = apps.get_model("bookmarks", "Profile")

    existing_user_ids = Profile.objects.values_list("user_id", flat=True)

    missing_users = User.objects.exclude(pk__in=existing_user_ids)

    Profile.objects.bulk_create(
        [Profile(user_id=user.pk) for user in missing_users]
    )


class Migration(migrations.Migration):

    dependencies = [
        ("bookmarks", "0002_profile"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(
            create_missing_profiles,
            migrations.RunPython.noop,
        ),
    ]
