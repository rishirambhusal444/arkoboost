import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("subscribers", "0071_tiktok_creator_discovery"),
    ]

    operations = [
        migrations.CreateModel(
            name="UserVideoWatchHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("youtube_video_id", models.CharField(max_length=32)),
                ("video_url", models.URLField(max_length=500)),
                ("video_title", models.CharField(blank=True, max_length=255)),
                ("channel_name", models.CharField(blank=True, max_length=255)),
                ("watched_seconds", models.PositiveIntegerField(default=0)),
                ("last_watched_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="video_watch_history",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "db_table": "user_video_watch_history",
                "ordering": ["-last_watched_at"],
            },
        ),
        migrations.AddConstraint(
            model_name="uservideowatchhistory",
            constraint=models.UniqueConstraint(
                fields=("user", "youtube_video_id"),
                name="uniq_user_video_watch_hist",
            ),
        ),
    ]
