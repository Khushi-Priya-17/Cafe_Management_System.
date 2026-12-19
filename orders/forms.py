from django import forms
from .models import Order, Payment


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['table', 'order_type', 'notes']
        widgets = {
            'table': forms.Select(attrs={'class': 'form-input'}),
            'order_type': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Special instructions...'}),
        }


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['method']
        widgets = {
            'method': forms.Select(attrs={'class': 'form-input'}),
        }
