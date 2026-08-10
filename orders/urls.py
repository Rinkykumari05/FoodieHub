from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart_detail, name='cart-detail'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add-to-cart'),
    path('cart/item/<int:item_id>/update/', views.update_cart_item, name='update-cart-item'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.OrderHistoryView.as_view(), name='order-history'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('restaurant-orders/', views.RestaurantOrdersView.as_view(), name='restaurant-orders'),
    path('restaurant-orders/<int:pk>/status/', views.update_order_status, name='update-order-status'),
    path('orders/<int:pk>/cancel/', views.cancel_order, name='cancel-order'),
]
