from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('school', '0007_learning_path'),
    ]

    operations = [
        migrations.AddField(
            model_name='section',
            name='display_name',
            field=models.CharField(
                blank=True,
                default='',
                max_length=200,
                help_text='Friendly name students see, e.g. Algebra I — Period 2',
            ),
        ),
        migrations.AddField(
            model_name='section',
            name='co_teachers',
            field=models.ManyToManyField(
                blank=True,
                related_name='co_teaching_sections',
                to=settings.AUTH_USER_MODEL,
                help_text='Extra teachers who can help this class',
            ),
        ),
    ]
