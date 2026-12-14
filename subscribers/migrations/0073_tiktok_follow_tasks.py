from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("subscribers", "0072_user_video_watch_history"),
    ]

    operations = [
        migrations.AddField(
            model_name="tiktokcreatorprofile",
            name="follow_score",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="tiktokcreatorprofile",
            name="total_verified",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="tiktokcreatorprofile",
            name="active_status_for_follow",
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.AddField(
            model_name="tiktokcreatorprofile",
            name="last_tasks_entry_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
        migrations.AddIndex(
            model_name="tiktokcreatorprofile",
            index=models.Index(fields=["active_status_for_follow", "follow_score"], name="tt_prof_active_score_idx"),
        ),
        migrations.CreateModel(
            name="TikTokFollowTaskAssign",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("followed_status", models.CharField(choices=[("assigned", "Assigned"), ("unverified", "Unverified"), ("verified", "Verified"), ("released", "Released")], db_index=True, default="assigned", max_length=16)),
                ("active_status", models.BooleanField(db_index=True, default=False)),
                ("clicked_follow_at", models.DateTimeField(auto_now=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("target_profile", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="target_follow_tasks", to="subscribers.tiktokcreatorprofile")),
                ("tiktok_profile", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="following_tasks", to="subscribers.tiktokcreatorprofile")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tiktok_follow_task_assignments", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "tiktok_follow_task_assign",
                "ordering": ["-updated_at", "-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="tiktokfollowtaskassign",
            index=models.Index(fields=["user", "target_profile", "followed_status"], name="tt_task_pair_state_idx"),
        ),
        migrations.AddIndex(
            model_name="tiktokfollowtaskassign",
            index=models.Index(fields=["followed_status", "user"], name="tt_task_state_owner_idx"),
        ),
        migrations.AddConstraint(
            model_name="tiktokfollowtaskassign",
            constraint=models.UniqueConstraint(fields=("user", "target_profile"), name="unique_tiktok_follow_task"),
        ),
        migrations.AlterField(
            model_name="ocrscanresult",
            name="platform",
            field=models.CharField(choices=[("youtube", "YouTube"), ("facebook", "Facebook"), ("tiktok", "TikTok")], db_index=True, max_length=16),
        ),
    ]
