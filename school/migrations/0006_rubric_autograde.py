from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('school', '0005_teacher_settings_video'),
    ]

    operations = [
        migrations.CreateModel(
            name='Rubric',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('instructions', models.TextField(blank=True, help_text='What the grader (human or future AI) should look for')),
                ('max_points', models.PositiveIntegerField(default=100)),
                ('criteria_json', models.TextField(blank=True, default='[]', help_text='JSON list of {name, points, description}')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.AddField(
            model_name='assignment',
            name='rubric',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='assignments',
                to='school.rubric',
            ),
        ),
        migrations.AddField(
            model_name='assignment',
            name='allow_auto_draft',
            field=models.BooleanField(
                default=False,
                help_text='Allow draft auto-score suggestions for teachers to review',
            ),
        ),
        migrations.AddField(
            model_name='submission',
            name='draft_grade',
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=6,
                null=True,
                help_text='Suggested score; not official until teacher confirms',
            ),
        ),
        migrations.AddField(
            model_name='submission',
            name='draft_feedback',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='submission',
            name='draft_source',
            field=models.CharField(
                blank=True,
                default='',
                max_length=40,
                help_text='e.g. rule_based, teacher, future_ai',
            ),
        ),
    ]
