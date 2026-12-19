from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta
from orders.models import Order, OrderItem


@login_required
def reports_dashboard(request):
    return render(request, 'reports/reports.html')


@login_required
def sales_data_api(request):
    """Return daily sales data for the last 30 days."""
    today = timezone.now().date()
    days = int(request.GET.get('days', 30))

    labels = []
    revenue = []
    order_counts = []

    for i in range(days - 1, -1, -1):
        day = today - timedelta(days=i)
        day_orders = Order.objects.filter(created_at__date=day).exclude(status='cancelled')
        day_revenue = day_orders.aggregate(total=Sum('total_amount'))['total'] or 0
        day_count = day_orders.count()

        labels.append(day.strftime('%b %d'))
        revenue.append(float(day_revenue))
        order_counts.append(day_count)

    return JsonResponse({
        'labels': labels,
        'revenue': revenue,
        'order_counts': order_counts,
    })


@login_required
def top_items_api(request):
    """Return top selling items."""
    today = timezone.now().date()
    days = int(request.GET.get('days', 30))
    start_date = today - timedelta(days=days)

    top_items = (
        OrderItem.objects
        .filter(order__created_at__date__gte=start_date)
        .exclude(order__status='cancelled')
        .values('menu_item__name')
        .annotate(
            total_qty=Sum('quantity'),
            total_revenue=Sum('order__total_amount')
        )
        .order_by('-total_qty')[:10]
    )

    return JsonResponse({
        'items': list(top_items),
    })


@login_required
def order_type_api(request):
    """Return order type breakdown."""
    today = timezone.now().date()
    days = int(request.GET.get('days', 30))
    start_date = today - timedelta(days=days)

    dine_in = Order.objects.filter(
        created_at__date__gte=start_date, order_type='dine_in'
    ).exclude(status='cancelled').count()

    takeaway = Order.objects.filter(
        created_at__date__gte=start_date, order_type='takeaway'
    ).exclude(status='cancelled').count()

    return JsonResponse({
        'dine_in': dine_in,
        'takeaway': takeaway,
    })
