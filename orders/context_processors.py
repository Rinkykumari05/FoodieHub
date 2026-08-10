def cart_count(request):
    if not request.user.is_authenticated:
        return {'nav_cart_count': 0, 'unread_notification_count': 0}
    count=0
    unread=0
    if getattr(request.user,'is_customer',lambda:False)():
        try: count=request.user.cart.total_items()
        except Exception: count=0
        unread=request.user.notifications.filter(is_read=False).count()
    return {'nav_cart_count':count,'unread_notification_count':unread}
