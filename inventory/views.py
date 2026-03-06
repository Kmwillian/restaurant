from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Stock, StockTransaction
from .forms import StockAdjustmentForm

def is_superadmin(user):
    return user.is_authenticated and user.role == 'SUPERADMIN'

@login_required
def stock_list(request):
    """List all stock items"""
    stocks = Stock.objects.select_related('menu_item__category').all()
    
    # Filter low stock if requested
    if request.GET.get('low_stock'):
        stocks = stocks.filter(quantity__lte=models.F('reorder_level'))
    
    return render(request, 'inventory/stock_list.html', {'stocks': stocks})

@login_required
@user_passes_test(is_superadmin)
def stock_adjust(request, pk):
    """Adjust stock quantity"""
    stock = get_object_or_404(Stock, pk=pk)
    
    if request.method == 'POST':
        form = StockAdjustmentForm(request.POST)
        if form.is_valid():
            transaction_type = form.cleaned_data['transaction_type']
            quantity = form.cleaned_data['quantity']
            notes = form.cleaned_data['notes']
            
            if transaction_type == 'IN':
                stock.add_stock(quantity, request.user, notes)
                messages.success(request, f'Added {quantity} {stock.unit} to {stock.menu_item.name}')
            else:
                stock.remove_stock(quantity, request.user, notes)
                messages.success(request, f'Removed {quantity} {stock.unit} from {stock.menu_item.name}')
            
            return redirect('inventory:stock_list')
    else:
        form = StockAdjustmentForm()
    
    return render(request, 'inventory/stock_adjust.html', {
        'form': form,
        'stock': stock
    })

@login_required
def stock_transactions(request, pk):
    """View stock transaction history"""
    stock = get_object_or_404(Stock, pk=pk)
    transactions = stock.transactions.all()[:50]
    
    return render(request, 'inventory/stock_transactions.html', {
        'stock': stock,
        'transactions': transactions
    })
