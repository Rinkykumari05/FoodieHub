from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['delivery_address']
        widgets = {'delivery_address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Flat / house number, street, area, city, state, pincode'})}

    def clean_delivery_address(self):
        address = self.cleaned_data['delivery_address'].strip()
        if len(address) < 10:
            raise forms.ValidationError('Please enter a complete delivery address.')
        return address
