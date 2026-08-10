from django.contrib import admin
from .models import User, SavedAddress, Notification, Favorite

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display=('username','first_name','phone','role','is_staff','is_active')
    list_filter=('role','is_staff','is_active')
    search_fields=('username','first_name','last_name','phone','email')

@admin.register(SavedAddress)
class SavedAddressAdmin(admin.ModelAdmin):
    list_display=('user','label','city','pincode','is_default')
    list_filter=('label','is_default','city')
    search_fields=('user__username','name','city','address_line')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display=('user','title','kind','is_read','created_at')
    list_filter=('kind','is_read')
    search_fields=('user__username','title','message')

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display=('user','restaurant','created_at')
    search_fields=('user__username','restaurant__name')
