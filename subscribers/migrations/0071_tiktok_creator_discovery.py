from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("subscribers", "0070_seed_channel_circles"),
    ]

    operations = [
        migrations.CreateModel(
            name="TikTokCreatorProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("display_name", models.CharField(blank=True, max_length=120)),
                ("profile_url", models.URLField(blank=True, max_length=500)),
                ("bio", models.TextField(blank=True, max_length=800)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="tiktok_creator_profile", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="TikTokCreatorRecommendation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("creator_name", models.CharField(max_length=120)),
                ("profile_url", models.URLField(max_length=500)),
                ("topic", models.CharField(blank=True, max_length=80)),
                ("description", models.TextField(blank=True, max_length=1500)),
                ("status", models.CharField(choices=[("pending", "Pending review"), ("approved", "Approved"), ("hidden", "Hidden")], db_index=True, default="pending", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tiktok_creator_recommendations", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
