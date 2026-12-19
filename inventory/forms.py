from django import forms
from .models import InventoryItem


class InventoryItemForm(forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = ['name', 'category', 'quantity', 'unit', 'reorder_level', 'cost_per_unit', 'supplier']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Item name'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '0', 'step': '0.01'}),
            'unit': forms.Select(attrs={'class': 'form-input'}),
            'reorder_level': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '10', 'step': '0.01'}),
            'cost_per_unit': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '0.00', 'step': '0.01'}),
            'supplier': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Supplier name'}),
        }
