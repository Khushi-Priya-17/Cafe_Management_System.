import os
import sys
import json
import django

# Set UTF-8 output encoding for Windows terminal
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_project.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from menu.models import Category, MenuItem
from tables.models import Table
from inventory.models import InventoryItem
from orders.models import Order, Payment

print("=" * 60)
print("RUNNING FULL SYSTEM VERIFICATION FOR CAFEFLOW")
print("=" * 60)

c = Client()

# 1. Login
print("\n[1] Testing Authentication...")
login_success = c.login(username='admin', password='admin123')
assert login_success, "Failed to login as admin"
print("  [OK] Successfully authenticated as superuser 'admin'")

# 2. Dashboard
print("\n[2] Testing Dashboard (/)...")
res = c.get('/')
assert res.status_code == 200, f"Dashboard returned {res.status_code}"
assert b'Revenue' in res.content
print("  [OK] Dashboard loaded (HTTP 200) with revenue and stats")

# 3. Menu Management
print("\n[3] Testing Menu Catalog (/menu/)...")
res = c.get('/menu/')
assert res.status_code == 200
print(f"  [OK] Menu items list loaded ({MenuItem.objects.count()} items in DB)")

res = c.get('/menu/categories/')
assert res.status_code == 200
print(f"  [OK] Categories list loaded ({Category.objects.count()} categories in DB)")

# Add item
hot_coffee = Category.objects.filter(name='Hot Coffee').first()
res = c.post('/menu/items/add/', {
    'category': hot_coffee.id,
    'name': 'Affogato Delight',
    'description': 'Espresso shot poured over rich vanilla gelato',
    'price': '230.00',
    'is_available': True,
})
assert res.status_code == 302, f"Failed to create menu item, status {res.status_code}"
new_item = MenuItem.objects.filter(name='Affogato Delight').first()
assert new_item is not None
print(f"  [OK] Created new menu item '{new_item.name}' (ID: {new_item.id})")

# 4. Tables Management
print("\n[4] Testing Floor Plan & Tables (/tables/)...")
res = c.get('/tables/')
assert res.status_code == 200
print(f"  [OK] Table list loaded ({Table.objects.count()} tables in DB)")

# Toggle table status
t1 = Table.objects.get(number=1)
old_status = t1.status
c.get(f'/tables/{t1.id}/toggle/')
t1.refresh_from_db()
print(f"  [OK] Table 1 status toggled: {old_status} -> {t1.status}")

# 5. Inventory Management
print("\n[5] Testing Stock & Inventory (/inventory/)...")
res = c.get('/inventory/')
assert res.status_code == 200
print(f"  [OK] Inventory list loaded ({InventoryItem.objects.count()} items in DB)")

res = c.post('/inventory/add/', {
    'name': 'Vanilla Bean Syrup',
    'category': 'beverages',
    'quantity': '15.00',
    'unit': 'l',
    'reorder_level': '5.00',
    'cost_per_unit': '320.00',
    'supplier': 'Monin Syrups',
})
assert res.status_code == 302
assert InventoryItem.objects.filter(name='Vanilla Bean Syrup').exists()
print("  [OK] Created new inventory item 'Vanilla Bean Syrup'")

# 6. Staff Management
print("\n[6] Testing Staff Team Directory (/staff/)...")
res = c.get('/staff/')
assert res.status_code == 200
print("  [OK] Staff directory loaded")

# 7. POS Order Creation
print("\n[7] Testing POS Order Creation (/orders/new/)...")
sample_items = MenuItem.objects.filter(is_available=True)[:2]
cart_payload = {
    'table_id': 3,
    'order_type': 'dine_in',
    'notes': 'Extra hot with brown sugar',
    'items': [
        {'id': sample_items[0].id, 'quantity': 2},
        {'id': sample_items[1].id, 'quantity': 1},
    ]
}
res = c.post(
    '/orders/new/',
    data=json.dumps(cart_payload),
    content_type='application/json',
    HTTP_X_REQUESTED_WITH='XMLHttpRequest'
)
assert res.status_code == 200
data = res.json()
assert data.get('success') is True, f"POS order failed: {data}"
order_id = data['order_id']
print(f"  [OK] POS order placed successfully! Generated Order #{order_id}")

# 8. Order Details & Status Workflow
print(f"\n[8] Testing Order Lifecycle for Order #{order_id}...")
res = c.get(f'/orders/{order_id}/')
assert res.status_code == 200
order = Order.objects.get(id=order_id)
print(f"  [OK] Order #{order_id} total amount: Rs {order.total_amount}")

# Advance status: pending -> preparing -> ready
c.post(f'/orders/{order_id}/status/', {'status': 'preparing'})
order.refresh_from_db()
assert order.status == 'preparing'
print("  [OK] Status updated to 'preparing'")

c.post(f'/orders/{order_id}/status/', {'status': 'ready'})
order.refresh_from_db()
assert order.status == 'ready'
print("  [OK] Status updated to 'ready'")

# 9. Payment Processing & Receipt
print(f"\n[9] Processing Payment for Order #{order_id}...")
res = c.post(f'/orders/{order_id}/pay/', {'method': 'upi'})
assert res.status_code == 302
order.refresh_from_db()
assert order.status == 'served'
assert hasattr(order, 'payment')
assert order.payment.method == 'upi'
print(f"  [OK] Payment confirmed: Rs {order.payment.amount} via {order.payment.get_method_display()}")

res = c.get(f'/orders/{order_id}/receipt/')
assert res.status_code == 200
print(f"  [OK] Printable receipt generated (HTTP 200)")

# 10. Reports Dashboard & Analytics APIs
print("\n[10] Testing Reports & Analytics...")
res = c.get('/reports/')
assert res.status_code == 200
print("  [OK] Reports dashboard loaded (HTTP 200)")

res = c.get('/reports/api/sales/?days=7')
assert res.status_code == 200
sales_json = res.json()
assert 'labels' in sales_json and 'revenue' in sales_json
print(f"  [OK] Sales API returned 7-day trend (Revenue data points: {len(sales_json['revenue'])})")

res = c.get('/reports/api/top-items/?days=30')
assert res.status_code == 200
top_json = res.json()
assert 'items' in top_json
print(f"  [OK] Top items API returned {len(top_json['items'])} items")

res = c.get('/reports/api/order-types/?days=30')
assert res.status_code == 200
type_json = res.json()
assert 'dine_in' in type_json and 'takeaway' in type_json
print(f"  [OK] Dining distribution: {type_json['dine_in']} Dine-In, {type_json['takeaway']} Takeaway")

print("\n" + "=" * 60)
print("ALL 10 MODULES VERIFIED SUCCESSFULLY WITH ZERO ERRORS!")
print("=" * 60)
