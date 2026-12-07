from django import forms

from .models import StockMovement


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ['product', 'movement_type', 'quantity', 'note']

    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        movement_type = cleaned_data.get('movement_type')
        quantity = cleaned_data.get('quantity')

        if product and quantity:
            if movement_type == StockMovement.MovementType.OUT:
                if quantity > product.stock:
                    raise forms.ValidationError(
                        f'Not enough stock. {product.code} has only '
                        f'{product.stock} {product.unit} in stock.'
                    )
        return cleaned_data
