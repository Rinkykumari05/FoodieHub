from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q, Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from accounts.models import Notification, Favorite
from .forms import MenuItemForm, RestaurantForm
from .models import MenuItem, Restaurant

class RestaurantListView(ListView):
    model = Restaurant
    template_name = 'restaurants/restaurant_list.html'
    context_object_name = 'restaurants'
    paginate_by = 12

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_customer():
            return redirect('owner-dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = Restaurant.objects.filter(is_active=True, approval_status=Restaurant.ApprovalStatus.APPROVED).distinct()
        q = self.request.GET.get('q', '').strip()
        city = self.request.GET.get('city', '').strip() or self.request.session.get('foodie_city', '')
        cuisine = self.request.GET.get('cuisine', '').strip()
        food_type = self.request.GET.get('food_type', '').strip().upper()
        explicit_food_filter = 'food_type' in self.request.GET
        sort = self.request.GET.get('sort', '').strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(menu_items__name__icontains=q) | Q(menu_items__category__icontains=q) | Q(cuisine_type__icontains=q)).distinct()
        if city and city != 'ALL':
            qs = qs.filter(city__iexact=city)
        if cuisine:
            qs = qs.filter(cuisine_type__icontains=cuisine)
        if not explicit_food_filter and self.request.session.get('foodie_veg_mode'):
            food_type = 'VEG'
        if food_type in ['VEG', 'NON_VEG']:
            qs = qs.filter(menu_items__food_type=food_type, menu_items__is_available=True).distinct()
        if sort == 'name':
            qs = qs.order_by('name')
        elif sort == 'rating':
            qs = sorted(qs, key=lambda r: float(r.rating), reverse=True)
        elif sort == 'delivery':
            qs = qs.order_by('name')
        return qs

    def get_context_data(self, **kwargs):
        c = super().get_context_data(**kwargs)
        base = Restaurant.objects.filter(approval_status=Restaurant.ApprovalStatus.APPROVED, is_active=True)
        c['cities'] = base.exclude(city='').values_list('city', flat=True).distinct().order_by('city')
        c['cuisines'] = base.exclude(cuisine_type='').values_list('cuisine_type', flat=True).distinct().order_by('cuisine_type')
        c['current_q'] = self.request.GET.get('q', '')
        c['current_city'] = self.request.GET.get('city', '') or self.request.session.get('foodie_city', '')
        c['current_cuisine'] = self.request.GET.get('cuisine', '')
        c['current_food_type'] = self.request.GET.get('food_type', '')
        c['current_sort'] = self.request.GET.get('sort', '')
        selected_city = self.request.session.get('foodie_city', '')
        shelf_base = base.filter(city__iexact=selected_city) if selected_city and selected_city != 'ALL' else base
        all_restaurants = list(shelf_base)
        fallback_map = {
            # Specific cuisines first so each demo category gets a relevant photo.
            'biryani': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=900&q=85',
            'momo': 'https://images.unsplash.com/photo-1625220194771-7ebdea0b70b9?auto=format&fit=crop&w=900&q=85',
            'pizza': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=900&q=85',
            'burger': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=85',
            'chinese': 'https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=900&q=85',
            'noodle': 'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=900&q=85',
            'dessert': 'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85',
            'cafe': 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=900&q=85',
            'south': 'https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=900&q=85',
            'indian': 'https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=85',
            'asian': 'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=900&q=85',
            'fast': 'https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=900&q=85',
        }
        default_fallback = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=900&q=85'

        # Local safety fallbacks: all of these files already exist in this project.
        local_fallbacks = [
            '/static/images/food/pizza1.svg',
            '/static/images/food/pizza2.svg',
            '/static/images/food/burger1.svg',
            '/static/images/food/burger2.svg',
            '/static/images/food/biryani1.svg',
            '/static/images/food/biryani2.svg',
            '/static/images/food/momo1.svg',
            '/static/images/food/chinese1.svg',
            '/static/images/food/noodle1.svg',
            '/static/images/food/dessert1.svg',
            '/static/images/food/indian1.svg',
            '/static/images/food/food1.svg',
        ]
        favorite_ids = set(Favorite.objects.filter(user=self.request.user, restaurant__in=all_restaurants).values_list('restaurant_id', flat=True))

        def apply_image_fallbacks(items):
            for idx, r in enumerate(items):
                r.is_favorite = r.pk in favorite_ids
                text = f'{r.name} {r.cuisine_type}'.lower()
                r.fallback_image = next((url for key, url in fallback_map.items() if key in text), default_fallback)
                r.local_fallback_image = local_fallbacks[idx % len(local_fallbacks)]
                # Some seeded demo rows can contain stale/non-existent media paths.
                # Check the actual file so a broken /media URL never wins over the web fallback.
                try:
                    r.has_valid_image = bool(r.image and r.image.name and r.image.storage.exists(r.image.name))
                except Exception:
                    r.has_valid_image = False

        # Apply to both the recommendation shelves and the actual paginated queryset.
        apply_image_fallbacks(all_restaurants)
        # get_context_data() returns a plain dict; the paginated queryset is in object_list.
        page_restaurants = c.get('object_list') or []
        apply_image_fallbacks(page_restaurants)
        c['recommended_restaurants'] = all_restaurants[:4]
        c['top_restaurants'] = sorted(all_restaurants, key=lambda r: float(r.rating), reverse=True)[:10]
        c['offer_restaurants'] = all_restaurants[:4]
        c['veg_mode_active'] = bool(self.request.session.get('foodie_veg_mode'))

        q = self.request.GET.get('q', '').strip()
        if q:
            menu_base = base
            if selected_city and selected_city != 'ALL':
                menu_base = menu_base.filter(city__iexact=selected_city)
            menu_qs = MenuItem.objects.filter(restaurant__in=menu_base, is_available=True).filter(
                Q(name__icontains=q) | Q(category__icontains=q) | Q(description__icontains=q) | Q(restaurant__name__icontains=q)
            ).select_related('restaurant').order_by('-created_at')[:10]
            menu_fallback = {
                'pizza':'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=700&q=85',
                'burger':'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=700&q=85',
                'biryani':'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=700&q=85',
                'momo':'https://images.unsplash.com/photo-1625220194771-7ebdea0b70b9?auto=format&fit=crop&w=700&q=85',
                'chinese':'https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=700&q=85',
                'noodle':'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=700&q=85',
                'dessert':'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=700&q=85',
                'cake':'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=700&q=85',
                'paneer':'https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=700&q=85',
            }
            default_food = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=700&q=85'
            local_fallbacks = ['/static/images/food/pizza1.svg','/static/images/food/burger1.svg','/static/images/food/biryani1.svg','/static/images/food/momo1.svg','/static/images/food/chinese1.svg','/static/images/food/dessert1.svg']
            for idx, item in enumerate(menu_qs):
                item.restaurant_name = item.restaurant.name
                text = f'{item.name} {item.category}'.lower()
                item.fallback_image = next((url for key, url in menu_fallback.items() if key in text), default_food)
                item.local_fallback_image = local_fallbacks[idx % len(local_fallbacks)]
            c['matched_menu_items'] = menu_qs
        else:
            c['matched_menu_items'] = []
        return c

class RestaurantDetailView(DetailView):
    model = Restaurant
    template_name = 'restaurants/restaurant_detail.html'
    context_object_name = 'restaurant'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_customer():
            return redirect('owner-dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Restaurant.objects.filter(is_active=True, approval_status=Restaurant.ApprovalStatus.APPROVED)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from orders.models import Order, OrderItem, Cart
        from accounts.models import Favorite
        ctx['menu_items'] = list(self.object.menu_items.filter(is_available=True))
        popularity = dict(OrderItem.objects.filter(menu_item__restaurant=self.object).values('menu_item_id').annotate(total=Sum('quantity')).values_list('menu_item_id', 'total'))
        local_fallbacks = ['/static/images/food/pizza1.svg','/static/images/food/pizza2.svg','/static/images/food/burger1.svg','/static/images/food/burger2.svg','/static/images/food/biryani1.svg','/static/images/food/biryani2.svg','/static/images/food/momo1.svg','/static/images/food/chinese1.svg','/static/images/food/noodle1.svg','/static/images/food/dessert1.svg']
        for idx, item in enumerate(ctx['menu_items']):
            item.local_fallback_image = local_fallbacks[idx % len(local_fallbacks)]
        cart = Cart.objects.filter(user=self.request.user).prefetch_related('items').first()
        cart_map = {ci.menu_item_id: ci for ci in cart.items.all()} if cart else {}
        menu_fallback = {
            'pizza':'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=900&q=85',
            'burger':'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=85',
            'biryani':'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=900&q=85',
            'momo':'https://images.unsplash.com/photo-1625220194771-7ebdea0b70b9?auto=format&fit=crop&w=900&q=85',
            'chinese':'https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=900&q=85',
            'noodle':'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=900&q=85',
            'dessert':'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85',
            'cake':'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85',
            'paneer':'https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=85',
            'chicken':'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=900&q=85',
            'rice':'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=900&q=85',
            'dosa':'https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=900&q=85',
            'paratha':'https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=85',
        }
        default_food = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=900&q=85'
        for item in ctx['menu_items']:
            item.orders_count = popularity.get(item.pk, 0)
            # Give the seeded/demo menu a few visually highlighted favourites even before real orders exist.
            if item.orders_count == 0 and any(word in f'{item.name} {item.category}'.lower() for word in ['biryani', 'pizza', 'burger', 'momos']):
                item.orders_count = 5
            item.cart_qty = cart_map.get(item.pk).quantity if item.pk in cart_map else 0
            item.cart_item_id = cart_map.get(item.pk).pk if item.pk in cart_map else None
            text = f'{item.name} {item.category}'.lower()
            item.fallback_image = next((url for key, url in menu_fallback.items() if key in text), default_food)
        ctx['restaurant_fallback_image'] = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1800&q=88'
        ctx['restaurant_local_fallback_image'] = '/static/images/food/food1.svg'
        user = self.request.user
        ctx['is_favorite'] = Favorite.objects.filter(user=user, restaurant=self.object).exists()
        return ctx

class OwnerRequiredMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self): return self.request.user.is_authenticated and self.request.user.is_restaurant_owner()

class OwnerDashboardView(OwnerRequiredMixin,ListView):
    model=Restaurant; template_name='restaurants/owner_dashboard.html'; context_object_name='restaurants'
    def get_queryset(self): return Restaurant.objects.filter(owner=self.request.user).annotate(order_count=Count('orders',distinct=True),revenue=Sum('orders__total_amount'))
    def get_context_data(self,**kwargs):
        ctx=super().get_context_data(**kwargs); from orders.models import Order
        owner_orders=Order.objects.filter(restaurant__owner=self.request.user); ctx['total_orders']=owner_orders.count(); ctx['pending_orders']=owner_orders.filter(status='PENDING').count(); ctx['active_orders']=owner_orders.filter(status__in=['CONFIRMED','PREPARING','OUT_FOR_DELIVERY']).count(); ctx['delivered_orders']=owner_orders.filter(status='DELIVERED').count(); ctx['revenue']=owner_orders.filter(status='DELIVERED').aggregate(total=Sum('total_amount'))['total'] or 0; ctx['recent_orders']=owner_orders.select_related('restaurant','user')[:8]; return ctx

class RestaurantCreateView(OwnerRequiredMixin,CreateView):
    model=Restaurant; form_class=RestaurantForm; template_name='restaurants/restaurant_form.html'; success_url=reverse_lazy('owner-dashboard')
    def form_valid(self,form):
        form.instance.owner=self.request.user; form.instance.approval_status=Restaurant.ApprovalStatus.PENDING; form.instance.is_active=False; response=super().form_valid(form); Notification.objects.create(user=self.request.user,kind='RESTAURANT',title='Restaurant submitted for approval',message=f'{form.instance.name} is waiting for admin approval.',link='/dashboard/'); return response

class RestaurantOwnedMixin(OwnerRequiredMixin):
    def get_queryset(self): return Restaurant.objects.filter(owner=self.request.user)
class RestaurantUpdateView(RestaurantOwnedMixin,UpdateView):
    model=Restaurant; form_class=RestaurantForm; template_name='restaurants/restaurant_form.html'; success_url=reverse_lazy('owner-dashboard')
    def form_valid(self,form):
        form.instance.approval_status=Restaurant.ApprovalStatus.PENDING; form.instance.is_active=False; messages.info(self.request,'Restaurant changes submitted for approval again.'); return super().form_valid(form)
class RestaurantDeleteView(RestaurantOwnedMixin,DeleteView):
    model=Restaurant; template_name='restaurants/restaurant_confirm_delete.html'; success_url=reverse_lazy('owner-dashboard')
class OwnerRestaurantMenuView(OwnerRequiredMixin,DetailView):
    model=Restaurant; template_name='restaurants/owner_restaurant_menu.html'; context_object_name='restaurant'
    def get_queryset(self): return Restaurant.objects.filter(owner=self.request.user)
    def get_context_data(self,**kwargs):
        c=super().get_context_data(**kwargs)
        c['menu_items']=self.object.menu_items.all()
        c['available_count']=self.object.menu_items.filter(is_available=True).count()
        c['categories']=self.object.menu_items.exclude(category='').values_list('category', flat=True).distinct()
        return c
class MenuItemCreateView(OwnerRequiredMixin,CreateView):
    model=MenuItem; form_class=MenuItemForm; template_name='restaurants/menuitem_form.html'
    def dispatch(self,request,*args,**kwargs): self.restaurant=get_object_or_404(Restaurant,pk=kwargs['restaurant_id'],owner=request.user); return super().dispatch(request,*args,**kwargs)
    def form_valid(self,form): form.instance.restaurant=self.restaurant; return super().form_valid(form)
    def get_success_url(self): return reverse_lazy('owner-restaurant-menu',args=[self.restaurant.pk])
    def get_context_data(self,**kwargs): c=super().get_context_data(**kwargs); c['restaurant']=self.restaurant; return c
class MenuItemUpdateView(OwnerRequiredMixin,UpdateView):
    model=MenuItem; form_class=MenuItemForm; template_name='restaurants/menuitem_form.html'
    def get_queryset(self): return MenuItem.objects.filter(restaurant__owner=self.request.user)
    def get_success_url(self): return reverse_lazy('owner-restaurant-menu',args=[self.object.restaurant.pk])
    def get_context_data(self,**kwargs): c=super().get_context_data(**kwargs); c['restaurant']=self.object.restaurant; return c
class MenuItemDeleteView(OwnerRequiredMixin,DeleteView):
    model=MenuItem; template_name='restaurants/menuitem_confirm_delete.html'
    def get_queryset(self): return MenuItem.objects.filter(restaurant__owner=self.request.user)
    def get_success_url(self): return reverse_lazy('owner-restaurant-menu',args=[self.object.restaurant.pk])

@require_POST
@login_required
def toggle_menu_availability(request, pk):
    item = get_object_or_404(MenuItem, pk=pk, restaurant__owner=request.user)
    item.is_available = not item.is_available
    item.save(update_fields=['is_available'])
    messages.success(request, f'{item.name} is now {"available" if item.is_available else "unavailable"}.')
    return redirect('owner-restaurant-menu', pk=item.restaurant_id)

class AdminRequiredMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self): return self.request.user.is_authenticated and self.request.user.is_staff

def admin_dashboard(request):
    if not request.user.is_staff: return redirect('restaurant-list')
    from orders.models import Order
    from accounts.models import User
    return render(request,'adminpanel/dashboard.html',{'pending_restaurants':Restaurant.objects.filter(approval_status='PENDING').select_related('owner'),'restaurant_count':Restaurant.objects.count(),'customer_count':User.objects.filter(role='CUSTOMER').count(),'order_count':Order.objects.count(),'revenue':Order.objects.filter(status='DELIVERED').aggregate(total=Sum('total_amount'))['total'] or 0})

def admin_restaurants(request):
    if not request.user.is_staff: return redirect('restaurant-list')
    qs=Restaurant.objects.select_related('owner')
    status=request.GET.get('status',''); q=request.GET.get('q','')
    if status: qs=qs.filter(approval_status=status)
    if q: qs=qs.filter(Q(name__icontains=q)|Q(owner__username__icontains=q))
    return render(request,'adminpanel/restaurants.html',{'restaurants':qs,'current_status':status,'q':q})

@require_POST
def approve_restaurant(request,pk):
    if not request.user.is_staff: return redirect('restaurant-list')
    r=get_object_or_404(Restaurant,pk=pk)
    r.approval_status=Restaurant.ApprovalStatus.APPROVED
    r.is_active=True
    r.approval_note=''
    r.save(update_fields=['approval_status','is_active','approval_note'])
    Notification.objects.create(user=r.owner,kind='RESTAURANT',title='Restaurant approved 🎉',message=f'{r.name} has been approved and is now live on FoodieHub.',link='/dashboard/')
    messages.success(request,f'{r.name} approved and published.')
    return redirect('admin-restaurants')

@require_POST
def reject_restaurant(request,pk):
    if not request.user.is_staff: return redirect('restaurant-list')
    r=get_object_or_404(Restaurant,pk=pk)
    reason=request.POST.get('reason','').strip() or 'Please review your restaurant details and submit the required changes.'
    r.approval_status=Restaurant.ApprovalStatus.REJECTED
    r.is_active=False
    r.approval_note=reason
    r.save(update_fields=['approval_status','is_active','approval_note'])
    Notification.objects.create(user=r.owner,kind='RESTAURANT',title='Restaurant needs changes',message=f'{r.name} was not approved. Reason: {reason}',link='/dashboard/')
    messages.warning(request,f'{r.name} rejected and the partner has been notified.')
    return redirect('admin-restaurants')
