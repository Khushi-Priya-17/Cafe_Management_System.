from django import forms
from .models import Table


class TableForm(forms.ModelForm):
    class Meta:
        model = Table
        fields = ['number', 'capacity', 'status', 'location']
        widgets = {
            'number': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Table number'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Seats'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'location': forms.Select(attrs={'class': 'form-input'}),
        }
