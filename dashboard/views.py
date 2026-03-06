from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from payments.models import CreditSale
from inventory.models import Stock

@login_required
def home(request):
    """Main dashboard"""
    user = request.user
    today = timezone.now().date()
    
    # Date range for stats (today)
    today_start = timezone.now().replace(hour=0, minute=0, second=0)
    
    if user.is_superadmin:
        # Superadmin dashboard
        # Today's stats
        today_orders = Order.objects.filter(created_at__gte=today_start)
        today_sales = today_orders.aggregate(
            total=Sum('total')
        )['total'] or 0
        
        # Pending credit
        pending_credit = CreditSale.objects.filter(
            status__in=['PENDING', 'PARTIAL', 'OVERDUE']
        ).aggregate(total=Sum('balance'))['total'] or 0
        
        # Low stock items
        low_stock_items = Stock.objects.filter(
            quantity__lte=F('reorder_level')
        ).select_related('menu_item')
        
        # Recent orders
        recent_orders = Order.objects.select_related('waiter').order_by('-created_at')[:10]
        
        context = {
            'today_orders_count': today_orders.count(),
            'today_sales': today_sales,
            'pending_credit': pending_credit,
            'low_stock_items': low_stock_items,
            'low_stock_count': low_stock_items.count(),
            'recent_orders': recent_orders,
        }
        
    else:
        # Waiter dashboard
        waiter_orders_today = Order.objects.filter(
            waiter=user,
            created_at__gte=today_start
        )
        
        context = {
            'orders_today': waiter_orders_today.count(),
            'sales_today': waiter_orders_today.aggregate(
                total=Sum('total')
            )['total'] or 0,
            'recent_orders': waiter_orders_today.order_by('-created_at')[:10],
        }
    
    return render(request, 'dashboard/home.html', context)
