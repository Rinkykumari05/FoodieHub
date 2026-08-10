# FoodieHub — Premium Django Food Delivery Demo

FoodieHub is a Zomato-style food discovery and ordering platform built with Django. It includes customer, restaurant-partner and admin workflows with a bright coral/warm-white design system.

## Included workflows

### Customer
- Mobile-number + demo OTP login
- Restaurant discovery, search, city and cuisine filters
- Veg / non-veg preference mode
- Restaurant details, menu categories and customer ratings
- Favourites and notifications
- Cart with restaurant switching protection
- Saved delivery addresses
- Checkout with item total, delivery fee and 5% tax calculation
- Order history and live status timeline

### Restaurant partner
- Partner login and onboarding
- Restaurant submission and admin approval workflow
- Approval / rejection note visible in dashboard
- Restaurant editing with re-approval
- Menu management with images, categories and availability toggles
- Incoming order workflow: accept → preparing → out for delivery → delivered
- Partner dashboard metrics and recent orders

### Admin
- Marketplace overview metrics
- Restaurant application search and status filters
- POST-only approve / reject actions
- Rejection reason captured and sent to the partner
- Django admin remains available for deeper management

## Run locally on Windows

```bat
python -m venv myenv
myenv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Demo partner

- Username: `demo_restaurant`
- Password: `Demo@12345`

## Demo customer

- Mobile: `9876543210`
- The demo OTP is shown on screen after requesting login.

## Important

For production, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS` in the environment. The OTP display is intentionally demo-only and should be replaced by an SMS provider before production use.


## Submission cleanup

- Python cache files (`__pycache__` and `.pyc`) are excluded from the final project package.
- Restaurant ratings are seeded demo ratings (1–5 stars) for the submission catalogue. There is intentionally no written review/comment system in the customer UI.
- The current checkout records orders and calculates totals. A live payment gateway is intentionally left as a future enhancement.
- OTP login is a session-based demonstration flow; integrate an SMS provider before production deployment.

## Submission notes

- Customer UI uses **ratings only**; there is no written review/comment feature.
- Restaurant Save uses the FoodieHub Collections concept and updates with AJAX without jumping to the top.
- Add/+/- menu controls update the cart in place without navigating away from the menu.
- Demo catalogue contains 24 restaurants: 4 each for Pizza, Burger, Biryani, Momos, Chinese and Desserts.
- Restaurant/menu photos use uploaded media when available and real-food remote fallback photography with local fallback assets.
- Location starts unset; customers choose a city from the location selector.
- `All` explicitly overrides Veg mode so customers can always see the complete catalogue.
- For deployment, configure secret key, allowed hosts, production database/media storage and replace the demo OTP flow.


## Deploy on Render

This repository includes `render.yaml` and `build.sh` for a Render deployment. Push the project root (the folder containing `manage.py`) to GitHub, then in Render choose **New → Blueprint**, connect the repository, and apply the Blueprint. Render's Django deployment guide recommends PostgreSQL, WhiteNoise, a build script, and Gunicorn for this setup.

The Blueprint provisions the Django web service and a PostgreSQL database. After the first deploy, create an admin account from the Render Shell with `python manage.py createsuperuser`. The demo catalogue can be created with `python manage.py seed_demo`.

Uploaded media is served by Django for this submission build. Render's default filesystem is ephemeral, so uploaded partner images can be lost on a future redeploy; persistent object storage should be added for a production-grade media system.
