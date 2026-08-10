from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('accounts','0001_initial'), ('restaurants','0001_initial')]
    operations = [migrations.CreateModel(name='Favorite', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('created_at', models.DateTimeField(auto_now_add=True)),
        ('restaurant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='favorited_by', to='restaurants.restaurant')),
        ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='favorites', to='accounts.user')),
    ], options={'ordering':['-created_at'], 'constraints':[models.UniqueConstraint(fields=['user','restaurant'], name='unique_user_favorite_restaurant')]})]
