from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from axes.models import AccessAttempt, AccessLog, AccessFailureLog
from .models import User

class CustomUserAdmin(UserAdmin):
    # Customize your admin interface here if needed
    pass

admin.site.register(User, CustomUserAdmin)