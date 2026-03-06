from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import MenuItem, Category
from .forms import MenuItemForm, CategoryForm

def is_superadmin(user):
    return user.is_authenticated and user.role == 'SUPERADMIN'

@login_required
def menuitem_list(request):
    """List all menu items"""
    items = MenuItem.objects.select_related('category').filter(is_active=True)
    categories = Category.objects.filter(is_active=True)
    
    # Filter by category if specified
    category_id = request.GET.get('category')
    if category_id:
        items = items.filter(category_id=category_id)
    
    return render(request, 'menu/menuitem_list.html', {
        'items': items,
        'categories': categories,
        'selected_category': category_id
    })

@login_required
@user_passes_test(is_superadmin)
def menuitem_create(request):
    """Create menu item"""
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save()
            
            # Create stock record if tracking inventory
            if item.track_inventory:
                from inventory.models import Stock
                Stock.objects.create(menu_item=item, quantity=0)
            
            messages.success(request, f'Menu item {item.name} created!')
            return redirect('menu:item_list')
    else:
        form = MenuItemForm()
    
    return render(request, 'menu/menuitem_form.html', {
        'form': form,
        'title': 'Add Menu Item'
    })

@login_required
@user_passes_test(is_superadmin)
def menuitem_update(request, pk):
    """Update menu item"""
    item = get_object_or_404(MenuItem, pk=pk)
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Menu item {item.name} updated!')
            return redirect('menu:item_list')
    else:
        form = MenuItemForm(instance=item)
    
    return render(request, 'menu/menuitem_form.html', {
        'form': form,
        'title': f'Update: {item.name}'
    })

@login_required
@user_passes_test(is_superadmin)
def menuitem_delete(request, pk):
    """Delete menu item"""
    item = get_object_or_404(MenuItem, pk=pk)
    if request.method == 'POST':
        name = item.name
        item.delete()
        messages.success(request, f'Menu item {name} deleted!')
        return redirect('menu:item_list')
    
    return render(request, 'menu/menuitem_confirm_delete.html', {'item': item})

