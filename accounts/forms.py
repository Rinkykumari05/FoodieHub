from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model

User = get_user_model()


class CustomerOTPForm(forms.Form):
    phone = forms.CharField(
        max_length=15,
        label='Mobile number',
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter 10-digit mobile number',
            'autocomplete': 'tel',
            'inputmode': 'numeric',
        })
    )

    def clean_phone(self):
        phone = ''.join(ch for ch in self.cleaned_data['phone'] if ch.isdigit())
        if phone.startswith('91') and len(phone) == 12:
            phone = phone[2:]
        if len(phone) != 10:
            raise forms.ValidationError('Please enter a valid 10-digit mobile number.')
        return phone


class OTPVerifyForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        min_length=6,
        label='6-digit OTP',
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter OTP',
            'autocomplete': 'one-time-code',
            'inputmode': 'numeric',
        })
    )


class CustomerSignupForm(forms.Form):
    name = forms.CharField(max_length=120, label='Your name')
    phone = forms.CharField(max_length=15, label='Mobile number',
                            widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number', 'inputmode': 'numeric'}))

    def clean_phone(self):
        phone = ''.join(ch for ch in self.cleaned_data['phone'] if ch.isdigit())
        if phone.startswith('91') and len(phone) == 12:
            phone = phone[2:]
        if len(phone) != 10:
            raise forms.ValidationError('Please enter a valid 10-digit mobile number.')
        return phone


class OwnerLoginForm(AuthenticationForm):
    username = forms.CharField(label='Username or email', widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Enter username or email','autocomplete':'username'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Enter password','autocomplete':'current-password'}))


class RegisterForm(forms.Form):
    name = forms.CharField(max_length=120, label='Owner name', widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Your full name'}))
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Choose a username'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control','placeholder':'Business email'}))
    phone = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'10-digit mobile number'}))
    password1 = forms.CharField(min_length=8, widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Create a strong password'}), label='Password')
    password2 = forms.CharField(min_length=8, widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Repeat your password'}), label='Confirm password')

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already in use.')
        return username

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password1') and cleaned.get('password1') != cleaned.get('password2'):
            self.add_error('password2', 'Passwords do not match.')
        return cleaned

    def save(self):
        user = User(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            phone=self.cleaned_data.get('phone', ''),
            role=User.Role.RESTAURANT,
        )
        user.set_password(self.cleaned_data['password1'])
        user.first_name = self.cleaned_data['name'].split()[0]
        user.last_name = ' '.join(self.cleaned_data['name'].split()[1:])
        user.save()
        return user
