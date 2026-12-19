import os
import django
import random
from datetime import timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_project.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from menu.models import Category, MenuItem
from tables.models import Table
from inventory.models import InventoryItem
from staff.models import StaffProfile
from orders.models import Order, OrderItem, Payment

print("Starting CaféFlow data seeding...")

# 1. Create Superuser / Admin
admin_user, created = User.objects.get_or_create(username='admin', defaults={
    'first_name': 'Alex',
    'last_name': 'Morgan',
    'email': 'admin@cafeflow.com',
    'is_staff': True,
    'is_superuser': True,
})
if created:
    admin_user.set_password('admin123')
    admin_user.save()
    StaffProfile.objects.create(
        user=admin_user,
        role='admin',
        phone='+91 9876543210',
        address='101 Skyline Avenue, Suite 4A',
        salary=Decimal('75000.00'),
    )
    print("Created superuser: admin / admin123")
else:
    print("Superuser admin already exists.")

# 2. Create Staff Members
staff_members = [
    ('sarah', 'Sarah', 'Jenkins', 'manager', 'sarah@cafeflow.com', '+91 9811122233', Decimal('45000.00')),
    ('rahul', 'Rahul', 'Verma', 'barista', 'rahul@cafeflow.com', '+91 9822233344', Decimal('28000.00')),
    ('priya', 'Priya', 'Nair', 'cashier', 'priya@cafeflow.com', '+91 9833344455', Decimal('25000.00')),
    ('marcus', 'Marcus', 'Chen', 'chef', 'marcus@cafeflow.com', '+91 9844455566', Decimal('38000.00')),
    ('anita', 'Anita', 'Sharma', 'waiter', 'anita@cafeflow.com', '+91 9855566677', Decimal('22000.00')),
]

for uname, fname, lname, role, email, phone, salary in staff_members:
    u, u_created = User.objects.get_or_create(username=uname, defaults={
        'first_name': fname,
        'last_name': lname,
        'email': email,
    })
    if u_created:
        u.set_password('password123')
        u.save()
        StaffProfile.objects.create(
            user=u,
            role=role,
            phone=phone,
            address='Café Staff Quarters',
            salary=salary,
        )
print("Created staff team.")

# 3. Create Categories
categories_data = [
    ('Hot Coffee', 'Handcrafted espresso beverages and pour-overs', '☕'),
    ('Cold Beverages', 'Iced coffees, cold brews, and artisan coolers', '🧊'),
    ('Artisan Teas', 'Organic whole-leaf teas and herbal infusions', '🍵'),
    ('Bakery & Pastries', 'Freshly baked artisanal croissants, muffins, and tarts', '🥐'),
    ('Sandwiches & Bites', 'Gourmet panini, toasties, and savory snacks', '🥪'),
    ('Desserts', 'Decadent cakes, brownies, and specialty desserts', '🍰'),
]

cats = {}
for name, desc, icon in categories_data:
    cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc, 'icon': icon})
    cats[name] = cat
print(f"Created {len(cats)} categories.")

# 4. Create Menu Items
menu_items_data = [
    # Hot Coffee
    ('Hot Coffee', 'Espresso Doppio', 'Rich and intense double shot of single-origin beans', Decimal('120.00')),
    ('Hot Coffee', 'Classic Cappuccino', 'Velvety steamed whole milk with dense microfoam over espresso', Decimal('180.00')),
    ('Hot Coffee', 'Caramel Macchiato', 'Freshly steamed milk with vanilla, marked with espresso and caramel drizzle', Decimal('220.00')),
    ('Hot Coffee', 'Spanish Latte', 'Sweetened condensed milk balanced with bold espresso', Decimal('210.00')),
    ('Hot Coffee', 'Hazelnut Mocha', 'Bittersweet mocha sauce and hazelnut syrup topped with steamed milk', Decimal('240.00')),

    # Cold Beverages
    ('Cold Beverages', 'Cold Brew Reserve', 'Slow-steeped for 18 hours, smooth and subtly sweet', Decimal('190.00')),
    ('Cold Beverages', 'Iced Vanilla Latte', 'Espresso and cold milk poured over ice with Madagascar vanilla', Decimal('210.00')),
    ('Cold Beverages', 'Mango Passion Cooler', 'Tropical mango puree infused with passion fruit and sparkling tonic', Decimal('170.00')),
    ('Cold Beverages', 'Iced Matcha Green Tea', 'Japanese culinary grade matcha shaken with milk and honey', Decimal('230.00')),

    # Artisan Teas
    ('Artisan Teas', 'Masala Chai Latte', 'Traditional spiced black tea simmered with fresh milk and cardamom', Decimal('140.00')),
    ('Artisan Teas', 'Earl Grey Lavender', 'Bergamot infused black tea with fragrant French lavender', Decimal('160.00')),
    ('Artisan Teas', 'Chamomile Mint', 'Calming caffeine-free infusion of whole chamomile flowers', Decimal('150.00')),

    # Bakery
    ('Bakery & Pastries', 'Butter Croissant', 'Flaky, golden-baked Parisian pastry layered with French butter', Decimal('150.00')),
    ('Bakery & Pastries', 'Almond Croissant', 'Filled with rich almond frangipane and topped with toasted flakes', Decimal('190.00')),
    ('Bakery & Pastries', 'Blueberry Muffin', 'Loaded with fresh organic blueberries and cinnamon crumble', Decimal('140.00')),

    # Sandwiches
    ('Sandwiches & Bites', 'Paneer Tikka Panini', 'Smoked spiced cottage cheese, mint chutney, and mozzarella', Decimal('240.00')),
    ('Sandwiches & Bites', 'Truffle Mushroom Toast', 'Sautéed wild mushrooms with truffle oil on toasted sourdough', Decimal('280.00')),
    ('Sandwiches & Bites', 'Classic Grilled Cheese', 'Triple blend cheddar, gruyère, and gouda on sourdough', Decimal('220.00')),

    # Desserts
    ('Desserts', 'Belgian Chocolate Brownie', 'Fudgy dark chocolate brownie served with warm chocolate ganache', Decimal('180.00')),
    ('Desserts', 'New York Cheesecake', 'Classic creamy baked cheesecake with berry compote', Decimal('260.00')),
]

items = []
for cat_name, item_name, desc, price in menu_items_data:
    item, _ = MenuItem.objects.get_or_create(
        name=item_name,
        category=cats[cat_name],
        defaults={'description': desc, 'price': price, 'is_available': True}
    )
    items.append(item)
print(f"Created {len(items)} menu items.")

# 5. Create Tables
tables_data = [
    (1, 2, 'indoor'),
    (2, 4, 'indoor'),
    (3, 4, 'indoor'),
    (4, 6, 'indoor'),
    (5, 2, 'indoor'),
    (6, 4, 'indoor'),
    (7, 2, 'outdoor'),
    (8, 4, 'outdoor'),
    (9, 4, 'outdoor'),
    (10, 6, 'outdoor'),
    (11, 2, 'balcony'),
    (12, 4, 'balcony'),
]

created_tables = []
for num, cap, loc in tables_data:
    t, _ = Table.objects.get_or_create(number=num, defaults={'capacity': cap, 'location': loc, 'status': 'available'})
    created_tables.append(t)
print(f"Created {len(created_tables)} tables.")

# 6. Create Inventory Items
inventory_data = [
    ('Arabica Coffee Beans', 'beverages', Decimal('15.5'), 'kg', Decimal('5.0'), Decimal('850.00'), 'Blue Mountain Imports'),
    ('Organic Whole Milk', 'dairy', Decimal('28.0'), 'l', Decimal('10.0'), Decimal('65.00'), 'Heritage Dairy'),
    ('Oat Milk (Barista Edition)', 'dairy', Decimal('8.0'), 'l', Decimal('5.0'), Decimal('190.00'), 'Oatly Co.'),
    ('Almond Milk', 'dairy', Decimal('3.5'), 'l', Decimal('4.0'), Decimal('210.00'), 'Raw Pressery'), # Low stock
    ('Refined White Sugar', 'spices', Decimal('25.0'), 'kg', Decimal('10.0'), Decimal('45.00'), 'City Grocers'),
    ('Brown Cane Sugar', 'spices', Decimal('12.0'), 'kg', Decimal('5.0'), Decimal('60.00'), 'PureCane Ltd'),
    ('Dutch Cocoa Powder', 'beverages', Decimal('2.0'), 'kg', Decimal('3.0'), Decimal('450.00'), 'Callebaut'), # Low stock
    ('Artisanal Sourdough Loaves', 'bakery', Decimal('14.0'), 'pcs', Decimal('5.0'), Decimal('95.00'), 'Local Hearth Bakery'),
    ('Croissant Dough Sheets', 'bakery', Decimal('20.0'), 'pcs', Decimal('10.0'), Decimal('60.00'), 'Paris Bakes'),
    ('Cheddar Cheese Block', 'dairy', Decimal('4.5'), 'kg', Decimal('2.0'), Decimal('550.00'), 'Amul Special'),
    ('Mozzarella Cheese', 'dairy', Decimal('6.0'), 'kg', Decimal('2.5'), Decimal('480.00'), 'Dlecta'),
    ('Assam CTC Tea Leaves', 'beverages', Decimal('9.0'), 'kg', Decimal('3.0'), Decimal('320.00'), 'Assam Estates'),
    ('Earl Grey Tea Bags', 'beverages', Decimal('60.0'), 'pcs', Decimal('20.0'), Decimal('12.00'), 'Twinings'),
    ('Chocolate Ganache', 'dairy', Decimal('1.2'), 'kg', Decimal('2.0'), Decimal('380.00'), 'ChocoDelight'), # Low stock
    ('Paper Coffee Cups (12oz)', 'other', Decimal('350.0'), 'pcs', Decimal('100.0'), Decimal('4.50'), 'EcoPack Supplies'),
]

for name, cat, qty, unit, reorder, cost, supplier in inventory_data:
    InventoryItem.objects.get_or_create(
        name=name,
        defaults={
            'category': cat,
            'quantity': qty,
            'unit': unit,
            'reorder_level': reorder,
            'cost_per_unit': cost,
            'supplier': supplier
        }
    )
print("Created inventory records.")

# 7. Create Historical Orders across last 14 days
now = timezone.now()
random.seed(42)

all_staff = list(User.objects.all())
available_items = list(MenuItem.objects.all())

order_count = 0
for day_offset in range(14, -1, -1):
    order_date = now - timedelta(days=day_offset)
    # Between 3 and 8 orders per day
    num_orders = random.randint(4, 9)

    for _ in range(num_orders):
        is_dine_in = random.choice([True, True, False])
        table = random.choice(created_tables) if is_dine_in else None
        staff = random.choice(all_staff)
        
        # Order time randomized between 8 AM and 9 PM
        random_hour = random.randint(8, 20)
        random_min = random.randint(0, 59)
        exact_created = order_date.replace(hour=random_hour, minute=random_min)

        status = 'served' if day_offset > 0 else random.choice(['pending', 'preparing', 'ready', 'served'])
        order = Order.objects.create(
            table=table,
            staff=staff,
            order_type='dine_in' if is_dine_in else 'takeaway',
            status=status,
            notes='Extra napkins please' if random.random() < 0.2 else '',
        )
        # Fix created_at timestamp
        Order.objects.filter(id=order.id).update(created_at=exact_created)

        # Add 1 to 4 items
        num_items = random.randint(1, 4)
        chosen_items = random.sample(available_items, num_items)
        for it in chosen_items:
            qty = random.randint(1, 3)
            OrderItem.objects.create(
                order=order,
                menu_item=it,
                quantity=qty,
                unit_price=it.price,
            )
        order.calculate_total()

        # If served, add Payment
        if status == 'served':
            Payment.objects.create(
                order=order,
                amount=order.total_amount,
                method=random.choice(['cash', 'card', 'upi']),
            )
            # update paid_at
            Payment.objects.filter(order=order).update(paid_at=exact_created + timedelta(minutes=random.randint(15, 45)))

        order_count += 1

# Update a couple of tables as occupied for today
Table.objects.filter(number__in=[2, 4, 8]).update(status='occupied')
Table.objects.filter(number__in=[6]).update(status='reserved')

print(f"Created {order_count} realistic orders with order items and payments across 14 days.")
print("Database seeding completed successfully!")
