from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import mark_notifications_read, CustomerLoginView, VerifyOTPView, CustomerProfileSetupView, OwnerLoginView, RegisterView, profile, edit_profile, add_address, delete_address, notifications, toggle_favorite, favorites, set_location, save_preferences, toggle_veg_mode
urlpatterns = [
 path('login/',CustomerLoginView.as_view(),name='login'), path('verify-otp/',VerifyOTPView.as_view(),name='verify-otp'), path('profile-setup/',CustomerProfileSetupView.as_view(),name='customer-profile-setup'),
 path('restaurant-login/',OwnerLoginView.as_view(),name='owner-login'), path('restaurant-signup/',RegisterView.as_view(),name='register'), path('logout/',LogoutView.as_view(next_page='login'),name='logout'),
 path('profile/',profile,name='profile'), path('profile/edit/',edit_profile,name='edit-profile'), path('profile/preferences/',save_preferences,name='save-preferences'), path('preferences/veg-mode/',toggle_veg_mode,name='toggle-veg-mode'), path('location/set/',set_location,name='set-location'), path('profile/addresses/add/',add_address,name='add-address'), path('profile/addresses/<int:pk>/delete/',delete_address,name='delete-address'),
 path('notifications/',notifications,name='notifications'), path('notifications/read/',mark_notifications_read,name='mark-notifications-read'), path('favorites/',favorites,name='favorites'), path('favorites/<int:pk>/toggle/',toggle_favorite,name='toggle-favorite'),
]
