from django import forms
from .models import MenuItem, Restaurant


class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ['name', 'description', 'cuisine_type', 'city', 'address', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Spice Route'}),
            'cuisine_type': forms.TextInput(attrs={'placeholder': 'e.g. North Indian, Chinese'}),
            'city': forms.TextInput(attrs={'placeholder': 'City'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell customers what makes your restaurant special.'}),
            'address': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Full restaurant address'}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 3:
            raise forms.ValidationError('Restaurant name should be at least 3 characters.')
        return name

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Please upload an image smaller than 5 MB.')
        return image


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price', 'category', 'food_type', 'image', 'is_available']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Paneer Butter Masala'}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Short, appetising description'}),
            'price': forms.NumberInput(attrs={'min': '1', 'step': '0.01', 'placeholder': '249'}),
            'category': forms.TextInput(attrs={'placeholder': 'e.g. Main Course'}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('Price must be greater than ₹0.')
        return price

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Please upload an image smaller than 5 MB.')
        return image
