from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import InventoryItem
from .forms import InventoryItemForm


@login_required
def inventory_list(request):
    items = InventoryItem.objects.all()

    category_filter = request.GET.get('category')
    if category_filter:
        items = items.filter(category=category_filter)

    stock_filter = request.GET.get('stock')
    if stock_filter == 'low':
        items = [i for i in items if i.is_low_stock]
    elif stock_filter == 'ok':
        items = [i for i in items if not i.is_low_stock]

    search = request.GET.get('search', '')
    if search:
        if isinstance(items, list):
            items = [i for i in items if search.lower() in i.name.lower()]
        else:
            items = items.filter(name__icontains=search)

    low_stock_count = sum(1 for i in InventoryItem.objects.all() if i.is_low_stock)

    context = {
        'items': items,
        'categories': InventoryItem.CATEGORY_CHOICES,
        'selected_category': category_filter,
        'stock_filter': stock_filter,
        'search': search,
        'low_stock_count': low_stock_count,
    }
    return render(request, 'inventory/inventory_list.html', context)


@login_required
def inventory_create(request):
    if request.method == 'POST':
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Inventory item added successfully!')
            return redirect('inventory_list')
    else:
        form = InventoryItemForm()
    return render(request, 'inventory/inventory_form.html', {'form': form, 'title': 'Add Inventory Item'})


@login_required
def inventory_edit(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    if request.method == 'POST':
        form = InventoryItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Inventory item updated successfully!')
            return redirect('inventory_list')
    else:
        form = InventoryItemForm(instance=item)
    return render(request, 'inventory/inventory_form.html', {'form': form, 'title': 'Edit Inventory Item', 'item': item})


@login_required
def inventory_delete(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Inventory item deleted successfully!')
    return redirect('inventory_list')
