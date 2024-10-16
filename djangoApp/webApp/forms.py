from django.contrib.auth.forms import UserCreationForm
from django import forms

from webApp.models import User


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username','email','password1','password2','user_type','phone_number']