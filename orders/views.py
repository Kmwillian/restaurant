from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
from .models import Order, OrderItem
from menu.models import MenuItem, Category
import json

@login_required
def create_order(request):
    """Create new order with cart system"""
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Get form data
                customer_name = request.POST.get('customer_name', '')
                table_number = request.POST.get('table_number', '')
                cart_data = json.loads(request.POST.get('cart_data', '[]'))
                
                if not cart_data:
                    messages.error(request, 'Cart is empty!')
                    return redirect('orders:create')
                
                # Create order
                order = Order.objects.create(
                    waiter=request.user,
                    customer_name=customer_name,
                    table_number=table_number,
                    status='PENDING'
                )
                
                # Add items
                for item in cart_data:
                    menu_item = MenuItem.objects.get(id=item['id'])
                    OrderItem.objects.create(
                        order=order,
                        menu_item=menu_item,
                        quantity=item['quantity'],
                        unit_price=menu_item.price,
                        notes=item.get('notes', '')
                    )
                
                messages.success(request, f'Order #{order.order_number} created successfully!')
                return redirect('orders:order_detail', pk=order.pk)
                
        except Exception as e:
            messages.error(request, f'Error creating order: {str(e)}')
            return redirect('orders:create_order')
    
    # GET request - show menu
    categories = Category.objects.filter(is_active=True).prefetch_related('items')
    return render(request, 'orders/create_order.html', {
        'categories': categories
    })

@login_required
def order_list(request):
    """List all orders"""
    orders = Order.objects.select_related('waiter').order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    # Filter by waiter (non-superadmins see only their orders)
    if not request.user.is_superadmin:
        orders = orders.filter(waiter=request.user)
    
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
def order_detail(request, pk):
    """Order details"""
    order = get_object_or_404(Order, pk=pk)
    
    # Check permissions
    if not request.user.is_superadmin and order.waiter != request.user:
        messages.error(request, 'You can only view your own orders!')
        return redirect('orders:list')
    
    return render(request, 'orders/order_detail.html', {'order': order})

@login_required
def kitchen_ticket(request, pk):
    """Print kitchen ticket"""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'orders/kitchen_ticket.html', {'order': order})

@login_required
def print_receipt(request, pk):
    """Print customer receipt"""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'orders/receipt.html', {'order': order})