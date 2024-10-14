from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from axes.models import AccessAttempt, AccessLog, AccessFailureLog
from .models import User

class CustomUserAdmin(UserAdmin):
    # Customize your admin interface here if needed
    pass

#admin.site.register(User, CustomUserAdmin)

class UserAdmin(admin.ModelAdmin):
    # List the fields you want to display in the admin
    list_display = (
        'id',
        'username',
        'first_name',
        'last_name',
        'email',
        'password',
        'is_superuser',
        'is_staff',
        'is_active',
        'user_type',
        'phone_number',
        'store_name',
        'date_joined',
        'last_login',
    )

admin.site.register(User, UserAdmin)
