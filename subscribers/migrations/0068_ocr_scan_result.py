from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("subscribers", "0067_remove_adminvideo_home_video_url_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="OCRScanResult",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("platform", models.CharField(choices=[("youtube", "YouTube"), ("facebook", "Facebook")], db_index=True, max_length=16)),
                ("extracted_handles", models.JSONField(blank=True, default=list)),
                ("matched_targets", models.JSONField(blank=True, default=list)),
                ("scan_status", models.CharField(choices=[("accepted", "Accepted"), ("no_match", "No match"), ("rejected", "Rejected")], db_index=True, default="rejected", max_length=16)),
                ("verified_count", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ocr_scan_results", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "ocr_scan_result",
                "ordering": ["-created_at"],
            },
        ),
    ]
