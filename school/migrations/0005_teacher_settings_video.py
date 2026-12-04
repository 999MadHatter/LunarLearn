from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('school', '0004_livesession'),
    ]

    operations = [
        migrations.AddField(
            model_name='lesson',
            name='video_url',
            field=models.URLField(blank=True, help_text='YouTube or other embed/watch URL'),
        ),
        migrations.CreateModel(
            name='TeacherSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('chat_enabled', models.BooleanField(default=True)),
                ('chat_block_links', models.BooleanField(default=True)),
                ('chat_max_per_10min', models.PositiveIntegerField(default=20)),
                ('games_unlocked', models.BooleanField(default=False, help_text='Students can open the games area')),
                ('tools_enabled', models.BooleanField(default=True)),
                ('elective_swaps_enabled', models.BooleanField(default=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('teacher', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='teacher_settings', to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
