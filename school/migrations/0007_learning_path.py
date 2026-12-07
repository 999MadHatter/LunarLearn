from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('school', '0006_rubric_autograde'),
    ]

    operations = [
        migrations.CreateModel(
            name='Unit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('order', models.PositiveIntegerField(default=0)),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='units', to='school.course')),
            ],
            options={'ordering': ['course', 'order', 'title']},
        ),
        migrations.AddField(
            model_name='lesson',
            name='unit',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lessons', to='school.unit'),
        ),
        migrations.AddField(
            model_name='lesson',
            name='video_search_query',
            field=models.CharField(blank=True, max_length=300, help_text='Query used for auto video lookup'),
        ),
        migrations.AddField(
            model_name='lesson',
            name='estimated_minutes',
            field=models.PositiveIntegerField(default=25),
        ),
        migrations.CreateModel(
            name='PreQuiz',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(default='Pre-quiz', max_length=200)),
                ('lesson', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='prequiz', to='school.lesson')),
            ],
        ),
        migrations.CreateModel(
            name='PreQuizQuestion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('prompt', models.TextField()),
                ('choice_a', models.CharField(max_length=300)),
                ('choice_b', models.CharField(max_length=300)),
                ('choice_c', models.CharField(max_length=300, blank=True)),
                ('choice_d', models.CharField(max_length=300, blank=True)),
                ('correct', models.CharField(max_length=1, default='A', help_text='A, B, C, or D')),
                ('order', models.PositiveIntegerField(default=0)),
                ('prequiz', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='questions', to='school.prequiz')),
            ],
            options={'ordering': ['order', 'id']},
        ),
        migrations.CreateModel(
            name='PreQuizAttempt',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('score', models.PositiveIntegerField(default=0)),
                ('max_score', models.PositiveIntegerField(default=0)),
                ('answers_json', models.TextField(blank=True, default='{}')),
                ('completed_at', models.DateTimeField(auto_now_add=True)),
                ('prequiz', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attempts', to='school.prequiz')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='prequiz_attempts', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='LessonProgress',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('read_done', models.BooleanField(default=False)),
                ('video_done', models.BooleanField(default=False)),
                ('prequiz_done', models.BooleanField(default=False)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress_rows', to='school.lesson')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lesson_progress', to=settings.AUTH_USER_MODEL)),
            ],
            options={'unique_together': {('student', 'lesson')}},
        ),
    ]
