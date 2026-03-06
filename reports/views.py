from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from payments.models import CreditSale, Payment
from accounts.models import User

def is_superadmin(user):
    return user.is_authenticated and user.role == 'SUPERADMIN'

@login_required
@user_passes_test(is_superadmin)
def sales_report(request):
    """Sales analytics report"""
    # Date range
    period = request.GET.get('period', 'today')
    today = timezone.now().date()
    
    if period == 'today':
        start_date = timezone.now().replace(hour=0, minute=0, second=0)
    elif period == 'week':
        start_date = timezone.now() - timedelta(days=7)
    elif period == 'month':
        start_date = timezone.now() - timedelta(days=30)
    else:
        start_date = timezone.now().replace(hour=0, minute=0, second=0)
    
    # Orders data
    orders = Order.objects.filter(created_at__gte=start_date, status='COMPLETED')
    
    total_sales = orders.aggregate(total=Sum('total'))['total'] or 0
    total_orders = orders.count()
    
    # Payment methods breakdown
    payments = Payment.objects.filter(order__created_at__gte=start_date)
    payment_breakdown = payments.values('payment_method').annotate(
        total=Sum('amount'),
        count=Count('id')
    )
    
    # Daily sales (for chart)
    daily_sales = orders.extra(
        select={'day': 'date(created_at)'}
    ).values('day').annotate(
        total=Sum('total'),
        count=Count('id')
    ).order_by('day')
    
    context = {
        'period': period,
        'total_sales': total_sales,
        'total_orders': total_orders,
        'average_order': total_sales / total_orders if total_orders > 0 else 0,
        'payment_breakdown': payment_breakdown,
        'daily_sales': list(daily_sales),
    }
    
    return render(request, 'reports/sales_report.html', context)

@login_required
@user_passes_test(is_superadmin)
def waiter_performance(request):
    """Waiter performance report"""
    # Date range
    period = request.GET.get('period', 'today')
    today = timezone.now().date()
    
    if period == 'today':
        start_date = timezone.now().replace(hour=0, minute=0, second=0)
    elif period == 'week':
        start_date = timezone.now() - timedelta(days=7)
    elif period == 'month':
        start_date = timezone.now() - timedelta(days=30)
    else:
        start_date = timezone.now().replace(hour=0, minute=0, second=0)
    
    # Waiter statistics
    waiters = User.objects.filter(role='WAITER')
    waiter_stats = []
    
    for waiter in waiters:
        orders = Order.objects.filter(
            waiter=waiter,
            created_at__gte=start_date,
            status='COMPLETED'
        )
        
        total_orders = orders.count()
        total_sales = orders.aggregate(total=Sum('total'))['total'] or 0
        
        waiter_stats.append({
            'waiter': waiter,
            'total_orders': total_orders,
            'total_sales': total_sales,
            'average_sale': total_sales / total_orders if total_orders > 0 else 0
        })
    
    # Sort by total sales
    waiter_stats.sort(key=lambda x: x['total_sales'], reverse=True)
    
    context = {
        'period': period,
        'waiter_stats': waiter_stats,
        'best_waiter': waiter_stats[0] if waiter_stats else None,
    }
    
    return render(request, 'reports/waiter_performance.html', context)