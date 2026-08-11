from django.conf import settings
from django.db import models
from django.urls import reverse
from cloudinary.models import CloudinaryField


class Restaurant(models.Model):
    class ApprovalStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending approval'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='restaurants')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    cuisine_type = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    image = CloudinaryField('image', folder='restaurants/', blank=True, null=True)
    approval_status = models.CharField(max_length=20, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)
    approval_note = models.TextField(blank=True, help_text='Admin note shown to the restaurant partner when approval needs attention.')
    is_active = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.3, help_text='Demo/display rating shown to customers.')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('restaurant-detail', args=[self.pk])


class MenuItem(models.Model):
    class FoodType(models.TextChoices):
        VEG = 'VEG', 'Veg'
        NON_VEG = 'NON_VEG', 'Non-Veg'

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='menu_items')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    category = models.CharField(max_length=100, blank=True)
    food_type = models.CharField(max_length=10, choices=FoodType.choices, default=FoodType.VEG)
    image = CloudinaryField('image', folder='menu_items/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.name} - {self.restaurant.name}'
