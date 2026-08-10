from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from restaurants.models import Restaurant, MenuItem


class Command(BaseCommand):
    help = "Create a polished Pune demo catalogue with four restaurants for every home craving category."

    def handle(self, *args, **options):
        User = get_user_model()
        owner, _ = User.objects.get_or_create(
            username='demo_restaurant',
            defaults={
                'first_name': 'Demo',
                'last_name': 'Restaurant',
                'email': 'partner@foodiehub.local',
                'role': User.Role.RESTAURANT,
                'phone': '9999999999',
            },
        )
        owner.role = User.Role.RESTAURANT
        owner.first_name, owner.last_name = 'Demo', 'Restaurant'
        owner.set_password('Demo@12345')
        owner.save()

        # Only demo-owned catalogue is refreshed. A real partner's restaurants are untouched.
        Restaurant.objects.filter(owner=owner).delete()

        # Exactly four restaurants per customer-facing craving category in Pune.
        catalog = {
            'Pizza': [
                ('The Pizza Lab', 'Pizza, Italian', 'FC Road, Pune', 4.7, [
                    ('Margherita Pizza', 'Pizza', 'VEG', 249), ('Farmhouse Pizza', 'Pizza', 'VEG', 329),
                    ('Chicken Pepperoni Pizza', 'Pizza', 'NON_VEG', 379), ('Garlic Bread', 'Sides', 'VEG', 149)]),
                ('Napoli House', 'Pizza, Italian', 'Koregaon Park, Pune', 4.6, [
                    ('Classic Margherita', 'Pizza', 'VEG', 269), ('Truffle Mushroom Pizza', 'Pizza', 'VEG', 399),
                    ('Chicken Pesto Pizza', 'Pizza', 'NON_VEG', 389), ('Cheesy Garlic Bread', 'Sides', 'VEG', 159)]),
                ('Crust & Co.', 'Pizza, Fast Food', 'Baner, Pune', 4.5, [
                    ('Loaded Veg Pizza', 'Pizza', 'VEG', 299), ('Peri Peri Paneer Pizza', 'Pizza', 'VEG', 349),
                    ('BBQ Chicken Pizza', 'Pizza', 'NON_VEG', 399), ('Cheese Dip', 'Sides', 'VEG', 99)]),
                ('Cheese Street', 'Pizza, Italian, Fast Food', 'Viman Nagar, Pune', 4.4, [
                    ('Cheese Burst Pizza', 'Pizza', 'VEG', 319), ('Corn & Jalapeno Pizza', 'Pizza', 'VEG', 299),
                    ('Chicken Tikka Pizza', 'Pizza', 'NON_VEG', 379), ('Garlic Knots', 'Sides', 'VEG', 139)]),
            ],
            'Burger': [
                ('Burger District', 'Burgers, Fast Food', 'Viman Nagar, Pune', 4.7, [
                    ('Classic Chicken Burger', 'Burgers', 'NON_VEG', 219), ('Smoky Veg Burger', 'Burgers', 'VEG', 189),
                    ('Loaded Fries', 'Sides', 'VEG', 159), ('Chocolate Shake', 'Drinks', 'VEG', 149)]),
                ('Stacked Burgers', 'Burgers, American', 'Kalyani Nagar, Pune', 4.6, [
                    ('Double Cheese Burger', 'Burgers', 'NON_VEG', 279), ('Crispy Veg Stack', 'Burgers', 'VEG', 199),
                    ('Chicken Wings', 'Sides', 'NON_VEG', 249), ('Oreo Shake', 'Drinks', 'VEG', 169)]),
                ('Grill Theory', 'Burgers, Fast Food', 'Hinjewadi, Pune', 4.5, [
                    ('Smash Beef Burger', 'Burgers', 'NON_VEG', 299), ('Paneer Grill Burger', 'Burgers', 'VEG', 209),
                    ('Peri Peri Fries', 'Sides', 'VEG', 139), ('Cold Coffee', 'Drinks', 'VEG', 129)]),
                ('Big Bite Co.', 'Burgers, Cafe', 'Wakad, Pune', 4.4, [
                    ('Big Bite Chicken Burger', 'Burgers', 'NON_VEG', 249), ('Mexican Veg Burger', 'Burgers', 'VEG', 219),
                    ('Cheese Fries', 'Sides', 'VEG', 159), ('Brownie Shake', 'Drinks', 'VEG', 179)]),
            ],
            'Biryani': [
                ('Biryani Junction', 'Biryani, Mughlai, Indian', 'Kharadi, Pune', 4.8, [
                    ('Chicken Biryani', 'Biryani', 'NON_VEG', 299), ('Veg Dum Biryani', 'Biryani', 'VEG', 249),
                    ('Paneer Tikka', 'Starters', 'VEG', 229), ('Gulab Jamun', 'Desserts', 'VEG', 99)]),
                ('Dum Pukht Pune', 'Biryani, Mughlai', 'Camp, Pune', 4.7, [
                    ('Lucknowi Chicken Biryani', 'Biryani', 'NON_VEG', 329), ('Awadhi Veg Biryani', 'Biryani', 'VEG', 259),
                    ('Mutton Seekh Kebab', 'Starters', 'NON_VEG', 289), ('Shahi Tukda', 'Desserts', 'VEG', 139)]),
                ('Hyderabadi Pot', 'Biryani, Hyderabadi', 'Hadapsar, Pune', 4.6, [
                    ('Hyderabadi Chicken Biryani', 'Biryani', 'NON_VEG', 319), ('Paneer Dum Biryani', 'Biryani', 'VEG', 269),
                    ('Chicken 65', 'Starters', 'NON_VEG', 229), ('Double Ka Meetha', 'Desserts', 'VEG', 129)]),
                ('Biryani Stories', 'Biryani, Indian', 'Aundh, Pune', 4.5, [
                    ('Special Chicken Biryani', 'Biryani', 'NON_VEG', 339), ('Mushroom Biryani', 'Biryani', 'VEG', 239),
                    ('Paneer 65', 'Starters', 'VEG', 219), ('Phirni', 'Desserts', 'VEG', 119)]),
            ],
            'Momos': [
                ('Momo Nation', 'Momos, Tibetan, Asian', 'Kothrud, Pune', 4.6, [
                    ('Steamed Chicken Momos', 'Momos', 'NON_VEG', 179), ('Veg Momos', 'Momos', 'VEG', 149),
                    ('Chilli Momos', 'Momos', 'VEG', 169), ('Thukpa', 'Noodles', 'VEG', 189)]),
                ('Momo House', 'Momos, Chinese', 'Baner, Pune', 4.5, [
                    ('Classic Veg Momos', 'Momos', 'VEG', 139), ('Chicken Momos', 'Momos', 'NON_VEG', 169),
                    ('Kurkure Momos', 'Momos', 'VEG', 189), ('Hakka Noodles', 'Noodles', 'VEG', 179)]),
                ('Himalayan Bites', 'Momos, Asian', 'Viman Nagar, Pune', 4.4, [
                    ('Afghani Chicken Momos', 'Momos', 'NON_VEG', 219), ('Tandoori Paneer Momos', 'Momos', 'VEG', 199),
                    ('Fried Momos', 'Momos', 'VEG', 159), ('Chilli Garlic Noodles', 'Noodles', 'VEG', 199)]),
                ('Dumpling Works', 'Momos, Fast Food', 'Wakad, Pune', 4.3, [
                    ('Cheese Corn Momos', 'Momos', 'VEG', 179), ('Chicken Schezwan Momos', 'Momos', 'NON_VEG', 199),
                    ('Pan Fried Momos', 'Momos', 'VEG', 169), ('Spring Rolls', 'Starters', 'VEG', 139)]),
            ],
            'Chinese': [
                ('Wok & Bowl', 'Chinese, Asian', 'Shankar Nagar, Pune', 4.6, [
                    ('Hakka Noodles', 'Chinese', 'VEG', 190), ('Chilli Paneer', 'Chinese', 'VEG', 210),
                    ('Chicken Fried Rice', 'Chinese', 'NON_VEG', 230), ('Veg Spring Rolls', 'Starters', 'VEG', 150)]),
                ('Dragon Wok', 'Chinese, Asian', 'Koregaon Park, Pune', 4.5, [
                    ('Schezwan Noodles', 'Chinese', 'VEG', 199), ('Kung Pao Chicken', 'Chinese', 'NON_VEG', 279),
                    ('Honey Chilli Potato', 'Starters', 'VEG', 189), ('Fried Rice', 'Chinese', 'VEG', 189)]),
                ('Chopstick Kitchen', 'Chinese, Pan Asian', 'Aundh, Pune', 4.4, [
                    ('Burnt Garlic Noodles', 'Chinese', 'VEG', 219), ('Chilli Chicken', 'Chinese', 'NON_VEG', 259),
                    ('Crispy Corn', 'Starters', 'VEG', 169), ('Veg Fried Rice', 'Chinese', 'VEG', 179)]),
                ('Shanghai Street', 'Chinese, Fast Food', 'Hadapsar, Pune', 4.3, [
                    ('Schezwan Fried Rice', 'Chinese', 'VEG', 199), ('Dragon Chicken', 'Chinese', 'NON_VEG', 289),
                    ('Chilli Garlic Paneer', 'Chinese', 'VEG', 219), ('Spring Rolls', 'Starters', 'VEG', 149)]),
            ],
            'Desserts': [
                ('Sweet Truth Pune', 'Desserts, Bakery', 'FC Road, Pune', 4.7, [
                    ('Chocolate Truffle Cake', 'Desserts', 'VEG', 249), ('Red Velvet Cake', 'Desserts', 'VEG', 279),
                    ('Brownie', 'Desserts', 'VEG', 129), ('Chocolate Mousse', 'Desserts', 'VEG', 149)]),
                ('Sugar Rush', 'Desserts, Bakery', 'Kalyani Nagar, Pune', 4.6, [
                    ('Lotus Biscoff Cheesecake', 'Desserts', 'VEG', 299), ('Belgian Chocolate Cake', 'Desserts', 'VEG', 289),
                    ('Tiramisu', 'Desserts', 'VEG', 249), ('Cookie Box', 'Desserts', 'VEG', 179)]),
                ('The Dessert Room', 'Desserts, Cafe', 'Baner, Pune', 4.5, [
                    ('New York Cheesecake', 'Desserts', 'VEG', 269), ('Choco Lava Cake', 'Desserts', 'VEG', 159),
                    ('Brownie Sundae', 'Desserts', 'VEG', 199), ('Cold Coffee', 'Drinks', 'VEG', 139)]),
                ('Bake & Bliss', 'Desserts, Bakery', 'Viman Nagar, Pune', 4.4, [
                    ('Blueberry Cheesecake', 'Desserts', 'VEG', 279), ('Chocolate Fudge Cake', 'Desserts', 'VEG', 259),
                    ('Red Velvet Cupcake', 'Desserts', 'VEG', 99), ('Choco Brownie', 'Desserts', 'VEG', 129)]),
            ],
        }

        descriptions = {
            'Pizza': 'Freshly baked with quality ingredients and a crisp, golden crust.',
            'Burger': 'Juicy, loaded and prepared fresh to order.',
            'Biryani': 'Slow-cooked aromatic rice layered with fragrant spices.',
            'Momos': 'Steamed or pan-fried dumplings served with house chutney.',
            'Chinese': 'Wok-tossed favourites prepared hot and fresh.',
            'Desserts': 'Freshly prepared sweet treats made for a perfect finish.',
        }
        item_descriptions = {
            'Chicken Biryani': 'Aromatic basmati rice, tender chicken and fragrant dum spices.',
            'Margherita Pizza': 'Classic tomato sauce, mozzarella and basil on a golden crust.',
            'Classic Chicken Burger': 'Juicy chicken patty, lettuce, cheese and house sauce.',
            'Steamed Chicken Momos': 'Tender chicken filling wrapped in soft steamed dumplings.',
            'Hakka Noodles': 'Wok-tossed noodles with vegetables and savoury Asian sauces.',
            'Chocolate Truffle Cake': 'Rich chocolate sponge layered with silky truffle cream.',
        }

        for category, restaurants in catalog.items():
            for name, cuisine, address, rating, menu in restaurants:
                restaurant = Restaurant.objects.create(
                    owner=owner,
                    name=name,
                    description=descriptions[category],
                    cuisine_type=cuisine,
                    city='Pune',
                    address=address,
                    approval_status=Restaurant.ApprovalStatus.APPROVED,
                    is_active=True,
                    rating=rating,
                )
                for item_name, item_category, food_type, price in menu:
                    MenuItem.objects.create(
                        restaurant=restaurant,
                        name=item_name,
                        category=item_category,
                        food_type=food_type,
                        price=price,
                        description=item_descriptions.get(item_name, f'Freshly prepared {item_name.lower()} with quality ingredients.'),
                        is_available=True,
                    )

        customer, _ = User.objects.get_or_create(
            phone='9876543210',
            defaults={'username': 'demo_customer', 'first_name': 'Rinky', 'role': User.Role.CUSTOMER},
        )
        customer.role = User.Role.CUSTOMER
        customer.first_name = customer.first_name or 'Demo'
        customer.save()

        self.stdout.write(self.style.SUCCESS('FoodieHub demo catalogue created: 24 Pune restaurants, 4 for each craving category.'))
        self.stdout.write('Restaurant login: demo_restaurant / Demo@12345')
        self.stdout.write('Customer OTP demo: use 9876543210, then the OTP shown on screen.')
