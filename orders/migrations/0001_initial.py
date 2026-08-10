from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts','0001_initial'), ('restaurants','0001_initial')]
    operations = [
        migrations.CreateModel(name='Cart', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='cart', to='accounts.user')),
        ]),
        migrations.CreateModel(name='Order', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('delivery_address', models.CharField(max_length=255)),
            ('status', models.CharField(choices=[('PENDING','Pending'),('CONFIRMED','Confirmed'),('PREPARING','Preparing'),('OUT_FOR_DELIVERY','Out for delivery'),('DELIVERED','Delivered'),('CANCELLED','Cancelled')], default='PENDING', max_length=20)),
            ('total_amount', models.DecimalField(decimal_places=2, max_digits=10)), ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
            ('restaurant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='restaurants.restaurant')),
            ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='accounts.user')),
        ], options={'ordering':['-created_at']}),
        migrations.CreateModel(name='CartItem', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('quantity', models.PositiveIntegerField(default=1)),
            ('cart', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='orders.cart')),
            ('menu_item', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='restaurants.menuitem')),
        ], options={'unique_together':{('cart','menu_item')}}),
        migrations.CreateModel(name='OrderItem', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('item_name', models.CharField(max_length=150)), ('price', models.DecimalField(decimal_places=2, max_digits=8)), ('quantity', models.PositiveIntegerField()),
            ('menu_item', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='restaurants.menuitem')),
            ('order', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='orders.order')),
        ]),
    ]
