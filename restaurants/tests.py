from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Restaurant


class RestaurantRatingTests(TestCase):
    def test_seed_rating_is_used(self):
        User = get_user_model()
        owner = User.objects.create_user(username='owner_test', password='pass12345')
        restaurant = Restaurant.objects.create(
            owner=owner, name='Test Restaurant', city='Pune',
            address='Test Address', rating=Decimal('4.3')
        )
        self.assertEqual(restaurant.rating, Decimal('4.3'))


class RestaurantModelTests(TestCase):
    def test_restaurant_string_and_url(self):
        User = get_user_model()
        owner = User.objects.create_user(username='owner_url', password='pass12345')
        restaurant = Restaurant.objects.create(
            owner=owner, name='Food Test', city='Pune', address='A'
        )
        self.assertEqual(str(restaurant), 'Food Test')
        self.assertIn(str(restaurant.pk), restaurant.get_absolute_url())
