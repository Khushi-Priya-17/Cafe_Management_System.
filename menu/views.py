from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, MenuItem
from .forms import CategoryForm, MenuItemForm


@login_required
def menu_list(request):
    categories = Category.objects.filter(is_active=True)
    items = MenuItem.objects.select_related('category').all()

    category_filter = request.GET.get('category')
    if category_filter:
        items = items.filter(category_id=category_filter)

    search = request.GET.get('search', '')
    if search:
        items = items.filter(name__icontains=search)

    context = {
        'items': items,
        'categories': categories,
        'selected_category': category_filter,
        'search': search,
    }
    return render(request, 'menu/menu_list.html', context)


@login_required
def menu_item_create(request):
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item created successfully!')
            return redirect('menu_list')
    else:
        form = MenuItemForm()
    return render(request, 'menu/item_form.html', {'form': form, 'title': 'Add Menu Item'})


@login_required
def menu_item_edit(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item updated successfully!')
            return redirect('menu_list')
    else:
        form = MenuItemForm(instance=item)
    return render(request, 'menu/item_form.html', {'form': form, 'title': 'Edit Menu Item', 'item': item})


@login_required
def menu_item_delete(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Menu item deleted successfully!')
    return redirect('menu_list')


@login_required
def menu_item_toggle(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    item.is_available = not item.is_available
    item.save(update_fields=['is_available'])
    status = 'available' if item.is_available else 'unavailable'
    messages.success(request, f'{item.name} marked as {status}.')
    return redirect('menu_list')


@login_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'menu/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'menu/category_form.html', {'form': form, 'title': 'Add Category'})


@login_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'menu/category_form.html', {'form': form, 'title': 'Edit Category', 'category': category})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
    return redirect('category_list')
