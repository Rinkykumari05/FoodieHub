from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts','0001_initial')]
    operations = [
        migrations.CreateModel(name='Restaurant', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=150)), ('description', models.TextField(blank=True)),
            ('cuisine_type', models.CharField(blank=True, max_length=100)), ('city', models.CharField(max_length=100)),
            ('address', models.CharField(max_length=255)), ('image', models.ImageField(blank=True, null=True, upload_to='restaurants/')),
            ('approval_status', models.CharField(choices=[('PENDING','Pending approval'),('APPROVED','Approved'),('REJECTED','Rejected')], default='PENDING', max_length=20)),
            ('is_active', models.BooleanField(default=False)), ('approval_note', models.TextField(blank=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='restaurants', to='accounts.user')),
        ], options={'ordering':['-created_at']}),
        migrations.CreateModel(name='MenuItem', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=150)), ('description', models.TextField(blank=True)),
            ('price', models.DecimalField(decimal_places=2, max_digits=8)), ('category', models.CharField(blank=True, max_length=100)),
            ('food_type', models.CharField(choices=[('VEG','Veg'),('NON_VEG','Non-Veg')], default='VEG', max_length=10)),
            ('image', models.ImageField(blank=True, null=True, upload_to='menu_items/')), ('is_available', models.BooleanField(default=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('restaurant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='menu_items', to='restaurants.restaurant')),
        ], options={'ordering':['category','name']}),
    ]
