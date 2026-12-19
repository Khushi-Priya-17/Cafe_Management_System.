from django.db import models


class InventoryItem(models.Model):
    UNIT_CHOICES = [
        ('kg', 'Kilograms'),
        ('g', 'Grams'),
        ('l', 'Liters'),
        ('ml', 'Milliliters'),
        ('pcs', 'Pieces'),
        ('pkt', 'Packets'),
    ]
    CATEGORY_CHOICES = [
        ('dairy', 'Dairy'),
        ('beverages', 'Beverages'),
        ('grains', 'Grains'),
        ('spices', 'Spices'),
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('bakery', 'Bakery'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='pcs')
    reorder_level = models.DecimalField(max_digits=10, decimal_places=2, default=10)
    cost_per_unit = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    supplier = models.CharField(max_length=200, blank=True)
    last_restocked = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} — {self.quantity} {self.unit}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level

    @property
    def stock_status(self):
        if self.quantity <= 0:
            return 'out'
        elif self.quantity <= self.reorder_level:
            return 'low'
        return 'ok'
