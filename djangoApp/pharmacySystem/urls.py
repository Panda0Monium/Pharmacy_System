"""
URL configuration for pharmacySystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from webApp import views
from webApp.views import PrescriptionListView

urlpatterns = [
    path('',  views.home, name='home'),
    # path('api/test/',  views.test_api, name='test_api'),
    path('admin/', admin.site.urls),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='users/logout.html'), name='logout'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('profile/', views.profile, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create-patient/', views.create_patient, name='create_patient'),
    path('select-patient/', views.select_patient, name='select_patient'),
    path('select-patient/<int:patient_id>/update/', views.update_patient, name='update_patient'),
    path('select-patient/<int:patient_id>/delete/', views.delete_patient, name='delete_patient'),
    path('create-pharmacy-staff/', views.create_pharmacy_staff, name='create_pharmacy_staff'),
    #path('prescription_info/<int:patientID>/', views.prescription_info, name='prescription_info'),
    path('prescription_info/<int:patientID>/', PrescriptionListView.as_view(),name='prescription_info'),
    path('unlock_account/',views.unlock_account, name='unlock_account'),
    # path("", include("django_nextjs.urls")),
    path('inventory/new/', views.add_inventory_item, name='enter_prescription'), 
    path('inventory/update/<int:inventory_id>/', views.update_inventory, name='update_inventory'), 
    path('prescription-activity-log/', views.prescription_activity_log, name='prescription_activity_log'),
    path('check-inventory/', views.check_inventory, name='check_inventory'),
]
