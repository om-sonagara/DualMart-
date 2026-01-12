from django import forms

PRODUCT_QUANTITY_CHOICES = [(i, str(i)) for i in range(1, 21)]

class CartAddProductForm(forms.Form):
    def __init__(self, *args, **kwargs):
        max_quantity = kwargs.pop('max_quantity', 20)
        super(CartAddProductForm, self).__init__(*args, **kwargs)
        # Limit to available stock, but cap at 20 normally or slightly higher if needed. 
        # Using 20 as reasonable default max for dropdown.
        limit = min(int(max_quantity), 20)
        if limit < 1:
            limit = 1
        choices = [(i, str(i)) for i in range(1, limit + 1)]
        self.fields['quantity'].choices = choices

    quantity = forms.TypedChoiceField(
                                choices=[], # Set in __init__
                                coerce=int)
    update = forms.BooleanField(required=False,
                                initial=False,
                                widget=forms.HiddenInput)
