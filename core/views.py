from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta
from orders.models import Order, Payment
from menu.models import MenuItem, Category
from tables.models import Table
from inventory.models import InventoryItem


@login_required
def dashboard_view(request):
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)

    # Today's stats
    today_orders = Order.objects.filter(created_at__date=today).exclude(status='cancelled')
    today_revenue = today_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    today_order_count = today_orders.count()

    # Pending orders
    pending_orders = Order.objects.filter(status__in=['pending', 'preparing']).count()

    # Tables occupied
    occupied_tables = Table.objects.filter(status='occupied').count()
    total_tables = Table.objects.count()

    # Low stock count
    low_stock_count = 0
    for item in InventoryItem.objects.all():
        if item.is_low_stock:
            low_stock_count += 1

    # Recent orders
    recent_orders = Order.objects.select_related('table', 'staff').order_by('-created_at')[:10]

    # Popular items (last 7 days)
    from orders.models import OrderItem
    popular_items = (
        OrderItem.objects
        .filter(order__created_at__date__gte=week_ago)
        .values('menu_item__name')
        .annotate(total_qty=Sum('quantity'))
        .order_by('-total_qty')[:5]
    )

    # Revenue last 7 days for chart
    revenue_data = []
    labels = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_revenue = (
            Order.objects
            .filter(created_at__date=day)
            .exclude(status='cancelled')
            .aggregate(total=Sum('total_amount'))['total'] or 0
        )
        labels.append(day.strftime('%a'))
        revenue_data.append(float(day_revenue))

    context = {
        'today_revenue': today_revenue,
        'today_order_count': today_order_count,
        'pending_orders': pending_orders,
        'occupied_tables': occupied_tables,
        'total_tables': total_tables,
        'low_stock_count': low_stock_count,
        'recent_orders': recent_orders,
        'popular_items': popular_items,
        'revenue_labels': labels,
        'revenue_data': revenue_data,
        'total_menu_items': MenuItem.objects.filter(is_available=True).count(),
    }
    return render(request, 'core/dashboard.html', context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')
