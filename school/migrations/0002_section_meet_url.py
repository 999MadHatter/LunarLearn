from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('school', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='section',
            name='meet_url',
            field=models.URLField(
                blank=True,
                help_text='Google Meet link for live classes (paste full https://meet.google.com/... URL)',
            ),
        ),
    ]
