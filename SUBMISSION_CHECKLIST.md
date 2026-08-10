# FoodieHub Submission Checklist

## Customer
- Select location from navbar without a fixed default city
- Search from the navbar
- Browse All / Veg / Non-Veg
- Open craving categories and restaurant results
- Open restaurant, view menu images and ratings
- Save/unsave restaurant without page reload
- Add item, increase/decrease quantity without leaving the menu
- Cart, checkout and order tracking

## Restaurant Partner
- Login
- Submit restaurant for approval
- See pending/approved/rejected status
- Add/edit/delete menu items
- Toggle availability
- Receive orders and advance order status

## Admin
- Django admin login
- Review restaurant applications
- Approve/reject with reason
- Verify customer/restaurant/order records

## Before deployment
- Set DJANGO_SECRET_KEY
- Set DJANGO_DEBUG=0
- Set DJANGO_ALLOWED_HOSTS
- Configure production database and media storage
- Replace demo OTP with an SMS provider
- Configure payment gateway if required
