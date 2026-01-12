from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Enter your username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}))

class BuyerRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Enter your email'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'password1': forms.PasswordInput(attrs={'placeholder': 'Create a password'}),
            'password2': forms.PasswordInput(attrs={'placeholder': 'Confirm your password'}),
        }
 
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'buyer'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class SupplierRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Enter your email'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'password1': forms.PasswordInput(attrs={'placeholder': 'Create a password'}),
            'password2': forms.PasswordInput(attrs={'placeholder': 'Confirm your password'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'supplier'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class SupplierProfileForm(forms.ModelForm):
    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter current password to confirm changes'}),
        required=False,
        label="Current Password (required to save changes)"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email address'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make password confirmation required only if other fields are changed
        if self.instance and self.instance.pk:
            self.fields['current_password'].required = True

    def clean_current_password(self):
        current_password = self.cleaned_data.get('current_password')
        if current_password and not self.instance.check_password(current_password):
            raise forms.ValidationError("Current password is incorrect.")
        return current_password

    def save(self, commit=True):
        # Only save if current password is provided and correct
        if self.cleaned_data.get('current_password'):
            return super().save(commit)
        return self.instance

class BuyerProfileForm(forms.ModelForm):
    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter current password to confirm changes'}),
        required=False,
        label="Current Password (required to save changes)"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email address'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make password confirmation required only if other fields are changed
        if self.instance and self.instance.pk:
            self.fields['current_password'].required = True

    def clean_current_password(self):
        current_password = self.cleaned_data.get('current_password')
        if current_password and not self.instance.check_password(current_password):
            raise forms.ValidationError("Current password is incorrect.")
        return current_password

    def save(self, commit=True):
        # Only save if current password is provided and correct
        if self.cleaned_data.get('current_password'):
            return super().save(commit)
        return self.instance