from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


CIRCLE_CATEGORIES = [
    ("education", "Education"),
    ("science", "Science"),
    ("comedy", "Comedy"),
    ("health", "Health"),
    ("wildlife", "Wildlife"),
    ("technology", "Technology"),
    ("music", "Music"),
    ("gaming", "Gaming"),
    ("sports", "Sports"),
    ("lifestyle", "Lifestyle"),
    ("news", "News"),
    ("entertainment", "Entertainment"),
    ("other", "Other"),
]


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("subscribers", "0068_ocr_scan_result"),
    ]

    operations = [
        migrations.CreateModel(
            name="ChannelCircle",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(choices=CIRCLE_CATEGORIES, max_length=32, unique=True)),
                ("name", models.CharField(max_length=80)),
                ("slug", models.SlugField(max_length=90, unique=True)),
                ("description", models.CharField(max_length=280)),
                ("is_active", models.BooleanField(db_index=True, default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="CircleMembership",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("joined_at", models.DateTimeField(auto_now_add=True)),
                ("circle", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="memberships", to="subscribers.channelcircle")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="circle_memberships", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-joined_at"]},
        ),
        migrations.CreateModel(
            name="CirclePost",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(blank=True, max_length=160)),
                ("body", models.TextField(blank=True, max_length=3000)),
                ("youtube_url", models.URLField(blank=True, max_length=500)),
                ("status", models.CharField(choices=[("pending", "Pending review"), ("approved", "Approved"), ("hidden", "Hidden")], db_index=True, default="pending", max_length=16)),
                ("created_at", models.DateTimeField(db_index=True, auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="circle_posts", to=settings.AUTH_USER_MODEL)),
                ("circle", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="posts", to="subscribers.channelcircle")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="CircleComment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("body", models.TextField(max_length=1500)),
                ("status", models.CharField(choices=[("pending", "Pending review"), ("approved", "Approved"), ("hidden", "Hidden")], db_index=True, default="pending", max_length=16)),
                ("created_at", models.DateTimeField(db_index=True, auto_now_add=True)),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="circle_comments", to=settings.AUTH_USER_MODEL)),
                ("post", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="subscribers.circlepost")),
            ],
            options={"ordering": ["created_at"]},
        ),
        migrations.AddConstraint(
            model_name="circlemembership",
            constraint=models.UniqueConstraint(fields=("circle", "user"), name="unique_channel_circle_member"),
        ),
    ]
