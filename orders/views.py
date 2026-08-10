from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.views.generic import DetailView, ListView

from restaurants.models import MenuItem
from accounts.models import Notification
from .forms import CheckoutForm
from .models import Cart, CartItem, Order, OrderItem


def _get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def _customer_or_redirect(request):
    return None if request.user.is_customer() else redirect('owner-dashboard')


@login_required
def add_to_cart(request, item_id):
    if (response := _customer_or_redirect(request)):
        return response
    menu_item = get_object_or_404(MenuItem.objects.select_related('restaurant'), pk=item_id, is_available=True, restaurant__is_active=True)
    cart = _get_cart(request.user)
    existing_item = cart.items.select_related('menu_item').first()
    if existing_item and existing_item.menu_item.restaurant_id != menu_item.restaurant_id:
        cart.items.all().delete()
        messages.info(request, 'Your cart was cleared because you switched restaurants. You can now add items from the new restaurant.')
    cart_item, created = CartItem.objects.get_or_create(cart=cart, menu_item=menu_item)
    if not created:
        cart_item.quantity += 1
        cart_item.save(update_fields=['quantity'])
    messages.success(request, f'{menu_item.name} added to your cart.')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'ok': True, 'quantity': cart_item.quantity, 'cart_count': cart.total_items(), 'item_id': menu_item.pk, 'cart_item_id': cart_item.pk})
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'restaurant-list'
    return redirect(next_url)


@login_required
def update_cart_item(request, item_id):
    if (response := _customer_or_redirect(request)):
        return response
    if request.method != 'POST':
        return redirect('cart-detail')
    cart_item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    action = request.POST.get('action')
    if action == 'increase':
        if not cart_item.menu_item.is_available or not cart_item.menu_item.restaurant.is_active:
            cart_item.delete()
            messages.warning(request, 'That item is no longer available.')
        else:
            cart_item.quantity += 1
            cart_item.save(update_fields=['quantity'])
    elif action == 'decrease':
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            cart_item.delete()
        else:
            cart_item.save(update_fields=['quantity'])
    elif action == 'remove':
        cart_item.delete()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        current = CartItem.objects.filter(pk=item_id, cart__user=request.user).first()
        cart = _get_cart(request.user)
        return JsonResponse({'ok': True, 'quantity': current.quantity if current else 0, 'cart_count': cart.total_items(), 'item_id': current.menu_item_id if current else None, 'cart_item_id': current.pk if current else None})
    return redirect(request.POST.get('next') or 'cart-detail')


@login_required
def cart_detail(request):
    if (response := _customer_or_redirect(request)):
        return response
    cart = _get_cart(request.user)
    return render(request, 'orders/cart.html', {'cart': cart})


@login_required
def checkout(request):
    if (response := _customer_or_redirect(request)):
        return response
    cart = _get_cart(request.user)
    items = list(cart.items.select_related('menu_item', 'menu_item__restaurant'))
    if not items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('restaurant-list')
    invalid = [i for i in items if not i.menu_item.is_available or not i.menu_item.restaurant.is_active]
    if invalid:
        cart.items.filter(pk__in=[i.pk for i in invalid]).delete()
        messages.warning(request, 'Some unavailable items were removed from your cart.')
        return redirect('cart-detail')
    restaurant = items[0].menu_item.restaurant
    saved_addresses = request.user.saved_addresses.all()
    if request.method == 'POST':
        post_data = request.POST.copy()
        address_id = post_data.get('address_id')
        if address_id:
            saved = request.user.saved_addresses.filter(pk=address_id).first()
            if saved:
                post_data['delivery_address'] = ', '.join(filter(None, [saved.address_line, saved.landmark, saved.city, saved.state, saved.pincode]))
        form = CheckoutForm(post_data)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.restaurant = restaurant
                order.total_amount = cart.total_price()
                order.save()
                for item in items:
                    OrderItem.objects.create(order=order, menu_item=item.menu_item, item_name=item.menu_item.name, price=item.menu_item.price, quantity=item.quantity)
                cart.items.all().delete()
            Notification.objects.create(user=request.user, kind=Notification.Kind.ORDER, title='Order placed successfully 🎉', message=f'Your order #{order.pk} from {restaurant.name} has been placed and is waiting for restaurant confirmation.', link=f'/orders/orders/{order.pk}/')
            messages.success(request, f'Order #{order.pk} placed successfully!')
            return redirect('order-detail', pk=order.pk)
    else:
        form = CheckoutForm(initial={'delivery_address': request.user.address})
    return render(request, 'orders/checkout.html', {'form': form, 'cart': cart, 'restaurant': restaurant, 'saved_addresses': saved_addresses, 'subtotal': cart.subtotal(), 'delivery_fee': cart.delivery_fee(), 'tax_amount': cart.tax_amount(), 'grand_total': cart.total_price()})


class OrderHistoryView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/order_history.html'
    context_object_name = 'orders'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_customer():
            return redirect('owner-dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related('restaurant')


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_customer():
            return redirect('owner-dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related('restaurant').prefetch_related('items')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['status_steps'] = [(Order.Status.PENDING, 'Order placed'), (Order.Status.CONFIRMED, 'Restaurant confirmed'), (Order.Status.PREPARING, 'Preparing your food'), (Order.Status.OUT_FOR_DELIVERY, 'Out for delivery'), (Order.Status.DELIVERED, 'Delivered')]
        order_statuses = [Order.Status.PENDING, Order.Status.CONFIRMED, Order.Status.PREPARING, Order.Status.OUT_FOR_DELIVERY, Order.Status.DELIVERED]
        ctx['completed_statuses'] = order_statuses[:order_statuses.index(self.object.status)] if self.object.status in order_statuses else []
        return ctx


class RestaurantOrdersView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/restaurant_orders.html'
    context_object_name = 'orders'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_restaurant_owner():
            return redirect('restaurant-list')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Order.objects.filter(restaurant__owner=self.request.user).select_related('user', 'restaurant').prefetch_related('items')


@login_required
def update_order_status(request, pk):
    if not request.user.is_restaurant_owner():
        return redirect('restaurant-list')
    if request.method != 'POST':
        return redirect('restaurant-orders')
    order = get_object_or_404(Order, pk=pk, restaurant__owner=request.user)
    new_status = request.POST.get('status')
    allowed = {Order.Status.PENDING: {Order.Status.CONFIRMED, Order.Status.CANCELLED}, Order.Status.CONFIRMED: {Order.Status.PREPARING, Order.Status.CANCELLED}, Order.Status.PREPARING: {Order.Status.OUT_FOR_DELIVERY}, Order.Status.OUT_FOR_DELIVERY: {Order.Status.DELIVERED}, Order.Status.DELIVERED: set(), Order.Status.CANCELLED: set()}
    if new_status in allowed.get(order.status, set()):
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        title_map = {Order.Status.CONFIRMED: 'Order confirmed ✅', Order.Status.PREPARING: 'Your food is being prepared 👨‍🍳', Order.Status.OUT_FOR_DELIVERY: 'Your order is out for delivery 🛵', Order.Status.DELIVERED: 'Order delivered 🎉', Order.Status.CANCELLED: 'Order cancelled'}
        Notification.objects.create(user=order.user, kind=Notification.Kind.ORDER, title=title_map.get(new_status, 'Order status updated'), message=f'Order #{order.pk} from {order.restaurant.name} is now {order.get_status_display()}.', link=f'/orders/orders/{order.pk}/')
        messages.success(request, f'Order #{order.pk} is now {order.get_status_display()}.')
    return redirect('restaurant-orders')


@login_required
def cancel_order(request, pk):
    if not request.user.is_customer():
        return redirect('owner-dashboard')
    if request.method != 'POST':
        return redirect('order-detail', pk=pk)
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status in {Order.Status.PENDING, Order.Status.CONFIRMED}:
        order.status = Order.Status.CANCELLED
        order.save(update_fields=['status', 'updated_at'])
        Notification.objects.create(user=order.restaurant.owner, kind=Notification.Kind.ORDER, title='Customer cancelled an order', message=f'Order #{order.pk} from {order.restaurant.name} was cancelled by the customer.')
        messages.success(request, f'Order #{order.pk} has been cancelled.')
    else:
        messages.warning(request, 'This order can no longer be cancelled.')
    return redirect('order-detail', pk=pk)
