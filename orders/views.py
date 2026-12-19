import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from menu.models import MenuItem, Category
from tables.models import Table
from .models import Order, OrderItem, Payment
from .forms import PaymentForm


@login_required
def order_list(request):
    orders = Order.objects.select_related('table', 'staff').prefetch_related('items__menu_item').all()

    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    search = request.GET.get('search', '')
    if search:
        orders = orders.filter(id__icontains=search)

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search': search,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'orders/order_list.html', context)


@login_required
def order_create(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('items')
    tables = Table.objects.filter(status='available')
    menu_items = MenuItem.objects.filter(is_available=True).select_related('category')

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            table_id = data.get('table_id')
            order_type = data.get('order_type', 'dine_in')
            notes = data.get('notes', '')
            cart_items = data.get('items', [])

            if not cart_items:
                return JsonResponse({'error': 'Cart is empty'}, status=400)

            order = Order.objects.create(
                table_id=table_id if table_id else None,
                staff=request.user,
                order_type=order_type,
                notes=notes,
            )

            for cart_item in cart_items:
                menu_item = MenuItem.objects.get(id=cart_item['id'])
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=cart_item['quantity'],
                    unit_price=menu_item.price,
                )

            order.calculate_total()

            # Mark table as occupied
            if table_id:
                Table.objects.filter(id=table_id).update(status='occupied')

            return JsonResponse({'success': True, 'order_id': order.id})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    context = {
        'categories': categories,
        'tables': tables,
        'menu_items': menu_items,
    }
    return render(request, 'orders/order_create.html', context)


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('table', 'staff').prefetch_related('items__menu_item'),
        pk=pk
    )
    has_payment = hasattr(order, 'payment')
    context = {
        'order': order,
        'has_payment': has_payment,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save(update_fields=['status'])

        # Free table when order is served or cancelled
        if new_status in ('served', 'cancelled') and order.table:
            order.table.status = 'available'
            order.table.save(update_fields=['status'])

        messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': order.status, 'display': order.get_status_display()})
    return redirect('order_detail', pk=order.pk)


@login_required
def order_payment(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if hasattr(order, 'payment'):
        messages.info(request, 'This order has already been paid.')
        return redirect('order_detail', pk=order.pk)

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.order = order
            payment.amount = order.total_amount
            payment.save()
            order.status = 'served'
            order.save(update_fields=['status'])
            if order.table:
                order.table.status = 'available'
                order.table.save(update_fields=['status'])
            messages.success(request, f'Payment of ₹{payment.amount} recorded for Order #{order.id}.')
            return redirect('order_receipt', pk=order.pk)
    else:
        form = PaymentForm()

    context = {
        'order': order,
        'form': form,
    }
    return render(request, 'orders/payment.html', context)


@login_required
def order_receipt(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('table', 'staff', 'payment').prefetch_related('items__menu_item'),
        pk=pk
    )
    context = {'order': order}
    return render(request, 'orders/receipt.html', context)


@login_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        if order.table:
            order.table.status = 'available'
            order.table.save(update_fields=['status'])
        order.delete()
        messages.success(request, f'Order deleted successfully!')
    return redirect('order_list')
