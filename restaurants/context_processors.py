from .models import Restaurant


def location_data(request):
    db_cities = list(
        Restaurant.objects.filter(
            approval_status=Restaurant.ApprovalStatus.APPROVED,
            is_active=True,
        ).exclude(city='').values_list('city', flat=True).distinct().order_by('city')
    )
    popular_cities = ['Bangalore', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur']
    cities = list(dict.fromkeys(popular_cities + db_cities))
    selected = request.session.get('foodie_city')
    return {
        'available_cities': cities,
        'selected_city': selected,
        'veg_mode': bool(request.session.get('foodie_veg_mode', False)),
        'appearance': request.session.get('foodie_appearance', 'light'),
    }
