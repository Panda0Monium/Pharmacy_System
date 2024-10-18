from django.contrib.auth.forms import UserCreationForm
from django import forms

from webApp.models import User, Patient, UserType


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username','email','password1','password2','user_type','phone_number']

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'date_of_birth', 'address', 'phone_number', 'email_address', 'insurance_information']


class PharmacyStaffForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'phone_number', 'store_name', 'user_type']

    def __init__(self, *args, **kwargs):
        super(PharmacyStaffForm, self).__init__(*args, **kwargs)
        self.fields['store_name'].required = False 
        self.fields['user_type'].choices = UserType.choices  

    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')
        store_name = cleaned_data.get('store_name')


        if user_type == UserType.OWNER and not store_name:
            self.add_error('store_name', 'Store name is required for owners.')
        
        return cleaned_data

