from django import forms

class StockAdjustmentForm(forms.Form):
    TRANSACTION_TYPES = [
        ('IN', 'Add Stock'),
        ('OUT', 'Remove Stock'),
    ]
    
    transaction_type = forms.ChoiceField(
        choices=TRANSACTION_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )

