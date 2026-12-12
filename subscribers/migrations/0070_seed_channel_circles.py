from django.db import migrations


CIRCLES = [
    ("education", "Education", "Learn together and share clear, useful educational channels and lessons.", "education"),
    ("science", "Science", "Explore science explainers, experiments, discoveries, and thoughtful questions.", "science"),
    ("comedy", "Comedy", "Share comedy channels and sketches that made you laugh, and talk about your favorites.", "comedy"),
    ("health", "Health", "Discuss evidence-minded health, fitness, and wellbeing videos.", "health"),
    ("wildlife", "Wildlife", "Discover wildlife, animal behavior, conservation, and nature documentary channels.", "wildlife"),
    ("technology", "Technology", "Find channels about technology, engineering, gadgets, and digital culture.", "technology"),
    ("music", "Music", "Share musicians, performances, music lessons, and behind-the-scenes videos.", "music"),
    ("gaming", "Gaming", "Recommend gaming channels, reviews, walkthroughs, and creator discussions.", "gaming"),
    ("sports", "Sports", "Share sports analysis, skills, stories, and memorable moments.", "sports"),
    ("lifestyle", "Lifestyle", "Exchange thoughtful recommendations about hobbies, food, travel, and everyday life.", "lifestyle"),
    ("news", "News & Current Affairs", "Discuss explainers and reporting that help make current events easier to understand.", "news-current-affairs"),
    ("entertainment", "Entertainment", "Recommend films, shows, creators, and other entertaining videos.", "entertainment"),
    ("other", "More Interests", "Share recommendations that do not fit another circle yet.", "more-interests"),
]


def seed_circles(apps, schema_editor):
    ChannelCircle = apps.get_model("subscribers", "ChannelCircle")
    for category, name, description, slug in CIRCLES:
        ChannelCircle.objects.get_or_create(
            category=category,
            defaults={"name": name, "description": description, "slug": slug, "is_active": True},
        )


class Migration(migrations.Migration):

    dependencies = [
        ("subscribers", "0069_channel_circles"),
    ]

    operations = [
        migrations.RunPython(seed_circles, migrations.RunPython.noop),
    ]
