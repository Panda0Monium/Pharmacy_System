from django.contrib.auth.forms import UserCreationForm

from django import forms

from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password

from webApp.models import User


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username','email','password1','password2','user_type','phone_number']

class PasswordResetForm(forms.Form):
    username = forms.CharField(max_length=150)
    old_password = forms.CharField(widget=forms.PasswordInput)
    new_password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if new_password and confirm_password:
            if new_password != confirm_password:
                raise forms.ValidationError("New passwords don't match!")
        
        return cleaned_data
