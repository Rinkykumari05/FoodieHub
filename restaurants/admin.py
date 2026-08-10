from django.contrib import admin
from .models import MenuItem, Restaurant
@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display=('name','owner','city','cuisine_type','approval_status','is_active','created_at')
    list_filter=('approval_status','is_active','city')
    search_fields=('name','city','owner__username','approval_note')
    actions=['approve_selected']
    @admin.action(description='Approve selected restaurants')
    def approve_selected(self,request,queryset): queryset.update(approval_status='APPROVED',is_active=True)
@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display=('name','restaurant','price','food_type','is_available')
    list_filter=('food_type','is_available')
    search_fields=('name','restaurant__name')
