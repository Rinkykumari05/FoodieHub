import random
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.views import View
from .forms import CustomerOTPForm, OTPVerifyForm, OwnerLoginForm, RegisterForm
from .models import User, SavedAddress, Notification, Favorite


def _otp(): return f'{random.randint(100000, 999999)}'

class CustomerLoginView(View):
    template_name = 'accounts/login.html'
    def get(self, request): return render(request, self.template_name, {'form': CustomerOTPForm()})
    def post(self, request):
        form = CustomerOTPForm(request.POST)
        if not form.is_valid(): return render(request, self.template_name, {'form': form})
        phone = form.cleaned_data['phone']; code = _otp()
        request.session['login_phone'] = phone; request.session['login_otp'] = code; request.session['login_otp_demo'] = code
        messages.info(request, f'Demo OTP: {code} — production would send this by SMS.')
        return redirect('verify-otp')

class VerifyOTPView(View):
    def get(self, request):
        if not request.session.get('login_phone'): return redirect('login')
        return render(request, 'accounts/verify_otp.html', {'form': OTPVerifyForm(), 'phone': request.session['login_phone'], 'demo_otp': request.session.get('login_otp_demo')})
    def post(self, request):
        form = OTPVerifyForm(request.POST); expected = request.session.get('login_otp')
        if not expected: messages.warning(request, 'Your OTP session expired.'); return redirect('login')
        if not form.is_valid() or form.cleaned_data['otp'] != expected:
            if form.is_valid(): form.add_error('otp', 'Incorrect OTP. Please try again.')
            return render(request, 'accounts/verify_otp.html', {'form': form, 'phone': request.session.get('login_phone'), 'demo_otp': request.session.get('login_otp_demo')})
        phone = request.session['login_phone']
        user = User.objects.filter(phone=phone).order_by('-date_joined', '-pk').first()
        created = user is None
        if created:
            user = User.objects.create(
                phone=phone,
                username=f'customer_{phone}',
                role=User.Role.CUSTOMER,
            )
        if user.role != User.Role.CUSTOMER:
            messages.error(request, 'This number belongs to a restaurant account.'); return redirect('login')
        login(request, user)
        for key in ['login_phone','login_otp','login_otp_demo']: request.session.pop(key, None)
        if created or not user.first_name: return redirect('customer-profile-setup')
        return redirect('restaurant-list')

class CustomerProfileSetupView(View):
    def get(self, request):
        if not request.user.is_authenticated or not request.user.is_customer(): return redirect('login')
        return render(request, 'accounts/profile_setup.html')
    def post(self, request):
        if not request.user.is_authenticated or not request.user.is_customer(): return redirect('login')
        name = request.POST.get('name','').strip(); address = request.POST.get('address','').strip()
        if not name: messages.error(request, 'Please enter your name.'); return render(request, 'accounts/profile_setup.html')
        parts = name.split(); request.user.first_name = parts[0]; request.user.last_name = ' '.join(parts[1:]); request.user.address = address; request.user.save()
        if address:
            SavedAddress.objects.create(user=request.user, label=SavedAddress.AddressType.HOME, name=name, phone=request.user.phone, address_line=address, city='', is_default=True)
        return redirect('restaurant-list')

class OwnerLoginView(View):
    template_name = 'accounts/owner_login.html'
    def get(self, request): return render(request, self.template_name, {'form': OwnerLoginForm(request=request)})
    def post(self, request):
        form = OwnerLoginForm(request=request, data=request.POST)
        if form.is_valid():
            user=form.get_user()
            if not user.is_restaurant_owner(): form.add_error(None, 'This login is for restaurant partners.')
            else: login(request,user); return redirect('owner-dashboard')
        return render(request,self.template_name,{'form':form})

class RegisterView(View):
    def get(self, request): return render(request,'accounts/register.html',{'form':RegisterForm()})
    def post(self, request):
        form=RegisterForm(request.POST)
        if form.is_valid():
            user=form.save(); login(request,user); messages.success(request,'Partner account created. Your restaurant will go live after admin approval.'); return redirect('restaurant-add')
        return render(request,'accounts/register.html',{'form':form})

@login_required
def edit_profile(request):
    if not request.user.is_customer():
        return redirect('owner-dashboard')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        if not name:
            messages.error(request, 'Please enter your name.')
            return redirect('edit-profile')
        parts = name.split()
        request.user.first_name = parts[0]
        request.user.last_name = ' '.join(parts[1:])
        request.user.email = email
        request.user.save(update_fields=['first_name', 'last_name', 'email'])
        messages.success(request, 'Your profile was updated successfully.')
        return redirect('profile')
    return render(request, 'accounts/edit_profile.html')

@login_required
def set_location(request):
    if request.method == 'POST':
        city = request.POST.get('city', '').strip()
        if city:
            request.session['foodie_city'] = city
            messages.success(request, f'Delivery location changed to {city}.')
    return redirect(request.POST.get('next') or 'restaurant-list')

@login_required
def toggle_veg_mode(request):
    if not request.user.is_customer():
        return redirect('owner-dashboard')
    if request.method == 'POST':
        request.session['foodie_veg_mode'] = request.POST.get('enabled') == '1'
        messages.success(request, 'Veg mode turned on.' if request.session['foodie_veg_mode'] else 'Veg mode turned off.')
    return redirect(request.POST.get('next') or 'restaurant-list')

@login_required
def save_preferences(request):
    if not request.user.is_customer():
        return redirect('owner-dashboard')
    if request.method == 'POST':
        request.session['foodie_veg_mode'] = request.POST.get('veg_mode') == 'on'
        request.session['foodie_appearance'] = request.POST.get('appearance', 'light')
        messages.success(request, 'Your preferences were saved.')
    return redirect('profile')

@login_required
def profile(request):
    if not request.user.is_customer(): return redirect('owner-dashboard')
    return render(request,'accounts/profile.html', {'saved_addresses': request.user.saved_addresses.all(), 'favorite_count': request.user.favorites.count(), 'unread_count': request.user.notifications.filter(is_read=False).count()})

@login_required
def add_address(request):
    if not request.user.is_customer(): return redirect('owner-dashboard')
    if request.method == 'POST':
        data=request.POST; make_default=data.get('is_default') == 'on'
        if make_default: request.user.saved_addresses.update(is_default=False)
        SavedAddress.objects.create(user=request.user,label=data.get('label','HOME'),name=data.get('name','').strip(),phone=data.get('phone','').strip(),address_line=data.get('address_line','').strip(),landmark=data.get('landmark','').strip(),city=data.get('city','').strip(),state=data.get('state','').strip(),pincode=data.get('pincode','').strip(),is_default=make_default or not request.user.saved_addresses.exists())
        messages.success(request,'Address saved successfully.'); return redirect('profile')
    return render(request,'accounts/address_form.html')

@login_required
def delete_address(request, pk):
    address=get_object_or_404(SavedAddress,pk=pk,user=request.user)
    if request.method == 'POST':
        address.delete(); messages.success(request,'Address removed.')
    return redirect('profile')

@login_required
def notifications(request):
    qs=request.user.notifications.all(); qs.filter(is_read=False).update(is_read=True)
    return render(request,'accounts/notifications.html',{'notifications':qs})

@login_required
def mark_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True); return redirect(request.POST.get('next') or 'notifications')

@login_required
def toggle_favorite(request, pk):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER') or 'restaurant-list')

    from restaurants.models import Restaurant
    restaurant=get_object_or_404(Restaurant,pk=pk,approval_status=Restaurant.ApprovalStatus.APPROVED,is_active=True)
    fav,created=Favorite.objects.get_or_create(user=request.user,restaurant=restaurant)
    saved = created
    if not created:
        fav.delete()
        messages.info(request,f'{restaurant.name} removed from your saved restaurants.')
    else:
        messages.success(request,f'{restaurant.name} saved to your collection.')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'ok': True, 'saved': saved, 'restaurant_id': restaurant.pk, 'message': f"{restaurant.name} {'saved to your collection' if saved else 'removed from your collection'}."})
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER') or 'restaurant-list')

@login_required
def favorites(request):
    if not request.user.is_customer(): return redirect('owner-dashboard')
    return render(request,'accounts/favorites.html',{'favorites':request.user.favorites.select_related('restaurant')})
