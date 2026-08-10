from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('restaurants', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='restaurant',
            name='rating',
            field=models.DecimalField(decimal_places=1, default=4.3, help_text='Demo/display rating shown to customers.', max_digits=2),
        ),
    ]
