import re
from urllib.parse import urlparse

from django.db import migrations, models


def backfill_tiktok_handles(apps, schema_editor):
    TikTokCreatorProfile = apps.get_model("subscribers", "TikTokCreatorProfile")
    database = schema_editor.connection.alias
    profiles = TikTokCreatorProfile.objects.using(database).exclude(profile_url="").values_list("pk", "profile_url")
    for profile_id, profile_url in profiles.iterator():
        path = urlparse(profile_url or "").path
        match = re.fullmatch(r"/@([a-z0-9._]{2,24})/?", path, re.IGNORECASE)
        if match:
            TikTokCreatorProfile.objects.using(database).filter(pk=profile_id).update(handle=match.group(1).lower())


class Migration(migrations.Migration):

    dependencies = [
        ("subscribers", "0073_tiktok_follow_tasks"),
    ]

    operations = [
        migrations.AddField(
            model_name="tiktokcreatorprofile",
            name="handle",
            field=models.CharField(blank=True, db_index=True, default="", max_length=24),
        ),
        migrations.RunPython(backfill_tiktok_handles, migrations.RunPython.noop),
    ]
