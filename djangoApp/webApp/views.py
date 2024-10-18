from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime

from webApp.forms import UserRegisterForm, PharmacyStaffForm, PatientForm
from webApp.models import Patient, User, UserType
from webApp.models import Patient, User, UserType, Prescription
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from axes.models import AccessAttempt, AccessLog
from axes.handlers.proxy import AxesProxyHandler
from django.views.decorators.http import require_POST


def is_pharmacist_or_manager(user):
    return user.user_type == UserType.OWNER or user.is_staff


def test_api(request):
    return JsonResponse({'message': 'Django and Next.js are connected!'})


@api_view(['GET'])
def home(request):
    return render(request, 'webApp/home.html')
def about(request):
    return render(request, 'webApp/about.html')
def profile(request):
    return render(request, 'users/profile.html')
def dashboard(request):
    return render(request, 'users/dashboard.html')
def patient(request):
    patients = Patient.objects.all() 
    return render(request, 'users/patient.html', {'patients': patients}) 

def staff(request):
    staff_members = User.objects.all() 
    return render(request, 'users/staff.html', {'staff_members': staff_members}) 

@login_required
def confirm_delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    return render(request, 'users/delete-patient.html', {'patient': patient})

@login_required
def confirm_delete_staff(request, user_id):
    user = get_object_or_404(User, id=user_id)
    return render(request, 'users/delete-patient.html', {'patient': patient})
    



@login_required
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/registration.html', {'form': form})


# @api_view(['GET'])
# def home(request):
#     return Response({
#         "message": "Welcome to the Pharmacy Management System. Log in to continue."
#     }, status=status.HTTP_200_OK)


# @api_view(['GET'])
# def dashboard(request):
#     return Response({
#         "message": "Welcome to the Pharmacy Management System Dashboard"
#     }, status=status.HTTP_200_OK)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def create_patient(request):
    if request.method == 'POST':
        data = request.data
        try:
            date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Please enter a valid date in YYYY-MM-DD format.")
            form = PatientForm(request.POST)
            return render(request, 'users/create-patient.html', {'form': form})

        patient = Patient.objects.create(
            name=data['name'],
            date_of_birth=date_of_birth,  
            address=data['address'],
            phone_number=data['phone_number'],
            email_address=data['email_address'],
            insurance_information=data['insurance_information']
        )
        return redirect('patient')

    else:
        form = PatientForm()
        return render(request, 'users/create-patient.html', {'form': form})




@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def update_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        form = PatientForm(request.data, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('patient')
            return Response({"message": "Patient updated successfully"}, status=status.HTTP_200_OK)
    
    form = PatientForm(instance=patient)
    return render(request, 'users/update-patient.html', {'form': form, 'patient': patient})





@api_view(['POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)

    # Check if the user is either a pharmacist or a manager
    if not is_pharmacist_or_manager(request.user):
        return Response({
            "error": "Only pharmacists or pharmacy managers can delete patient accounts."
        }, status=status.HTTP_403_FORBIDDEN)

    patient.delete()
    messages.success(request, f'Patient {patient.name} has been deleted successfully.')
    
    return redirect('patient')  

        
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def create_pharmacy_staff(request):
    # if request.user.user_type != UserType.OWNER:
    #     messages.error(request, "Only pharmacy managers can create staff accounts.")
    #     return redirect('staff')

    if request.method == 'POST':
        form = PharmacyStaffForm(request.POST)
        if form.is_valid():
            staff_user = form.save(commit=False)
            staff_user.password = make_password(form.cleaned_data['password'])
            staff_user.user_type = UserType.STAFF 
            staff_user.save()
            messages.success(request, 'Pharmacy staff account created successfully.')
            return redirect('staff')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PharmacyStaffForm()
    return render(request, 'users/create-pharmacy-staff.html', {'form': form})



@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def update_pharmacy_staff(request, staff_id):
    staff = get_object_or_404(User, id=staff_id)
    
    if request.method == 'POST':
        form = PharmacyStaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pharmacy staff updated successfully.')
            return redirect('staff')
    else:
        form = PharmacyStaffForm(instance=staff)

    return render(request, 'users/update-pharmacy-staff.html', {'form': form, 'staff': staff})


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def delete_pharmacy_staff(request, staff_id):
    staff = get_object_or_404(User, id=staff_id)

    if request.method == 'POST' or request.method == 'DELETE':
        staff.delete()
        messages.success(request, 'Pharmacy staff member deleted successfully.')
        return redirect('staff')

    return render(request, 'users/delete-pharmacy-staff.html', {'staff': staff})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def prescription_info(request, patientID):
    if request.method == 'POST':
        try:
            prescriptions = Prescription.objects.filter(patient=patientID)

            return Response({
                "prescriptions": prescriptions
            }, status=status.HTTP_200_OK)
        except Prescription.DoesNotExist:
            return Response({
                "error": "PRESCRIPTION_NOT_FOUND"
            }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
# @permission_classes([IsAuthenticated])
def unlock_account(request, user):
    if request.method == 'POST':

        try:
            AxesProxyHandler.reset_attempts(username=user)
            return JsonResponse({"message": f"Login attempts for {user} have been reset."}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
