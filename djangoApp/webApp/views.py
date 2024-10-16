from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.decorators import api_view # permission_classes
from rest_framework.response import Response
from rest_framework import status

from webApp.forms import UserRegisterForm
from webApp.models import Patient, User, UserType, Prescription, Inventory, PrescriptionActivityLog, UserType, OrderInformation
# from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from axes.models import AccessAttempt, AccessLog
from axes.handlers.proxy import AxesProxyHandler
from django.views.decorators.http import require_POST


def is_pharmacist(user):
    return user.user_type == UserType.OWNER or user.is_staff


def is_pharmacy_staff(user):
    return user.user_type == UserType.STAFF 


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


@api_view(['GET'])
def dashboard(request):
    return Response({
        "message": "Welcome to the Pharmacy Management System Dashboard"
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
# @permission_classes([IsAuthenticated])
def create_patient(request):
    if request.method == 'POST':
        data = request.data
        patient = Patient.objects.create(
            name=data['name'],
            date_of_birth=data['date_of_birth'],
            address=data['address'],
            phone_number=data['phone_number'],
            email_address=data['email_address'],
            insurance_information=data['insurance_information']
        )
        return Response({
            "message": "Patient account created successfully",
            "patient": {
                "name": patient.name,
                "date_of_birth": patient.date_of_birth,
                "address": patient.address,
                "phone_number": patient.phone_number,
                "email_address": patient.email_address,
                "insurance_information": patient.insurance_information
            }
        }, status=status.HTTP_201_CREATED)


@api_view(['PUT'])
# @permission_classes([IsAuthenticated])
def update_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'PUT':
        data = request.data
        patient.name = data.get('name', patient.name)
        patient.date_of_birth = data.get('date_of_birth', patient.date_of_birth)
        patient.address = data.get('address', patient.address)
        patient.phone_number = data.get('phone_number', patient.phone_number)
        patient.email_address = data.get('email_address', patient.email_address)
        patient.insurance_information = data.get('insurance_information', patient.insurance_information)
        patient.save()

        return Response({
            "message": "Patient account updated successfully",
            "patient": {
                "name": patient.name,
                "date_of_birth": patient.date_of_birth,
                "address": patient.address,
                "phone_number": patient.phone_number,
                "email_address": patient.email_address,
                "insurance_information": patient.insurance_information
            }
        }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
# @permission_classes([IsAuthenticated])
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'DELETE':
        if not is_pharmacist_or_manager(request.user):
            return Response({
                "error": "Only pharmacists or pharmacy managers can delete patient accounts"
            }, status=status.HTTP_403_FORBIDDEN)

        patient.delete()
        return Response({
            "message": "Patient account deleted successfully"
        }, status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
# @permission_classes([IsAuthenticated])
def select_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    return Response({
        "patient": {
            "name": patient.name,
            "date_of_birth": patient.date_of_birth,
            "address": patient.address,
            "phone_number": patient.phone_number,
            "email_address": patient.email_address,
            "insurance_information": patient.insurance_information
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
# @permission_classes([IsAuthenticated])
def create_pharmacy_staff(request):
    if request.method == 'POST':
        data = request.data
        if request.user.user_type != UserType.OWNER:
            return Response({
                "error": "Only the pharmacy manager can create pharmacy staff accounts"
            }, status=status.HTTP_403_FORBIDDEN)

        staff_user = User.objects.create(
            username=data['username'],
            password=make_password(data['password']),
            user_type=UserType.STAFF,
            phone_number=data.get('phone_number', ''),
            store_name=data.get('store_name', '')
        )
        return Response({
            "message": "Pharmacy staff account created successfully",
            "staff": {
                "username": staff_user.username,
                "user_type": staff_user.user_type,
                "phone_number": staff_user.phone_number,
                "store_name": staff_user.store_name
            }
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
# @permission_classes([IsAuthenticated])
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

@api_view(['POST'])
def enter_new_prescription(request):
    if not is_pharmacy_staff(request.user):
        return Response({
            "error": "Only pharmacy personnel can enter new prescriptions."
        }, status=status.HTTP_403_FORBIDDEN)

    data = request.data
    patient = get_object_or_404(Patient, id=data['patient_id'])

    prescription = Prescription.objects.create(
        patient = patient,
        medication = data['medication'],
        medication_amount = data['medication_amount'],
        status = 'not_filled',
        prescription_number=data['prescription_number']
    )

    return Response({
        "message": "Prescription entered successfully",
        "prescription": {
            "patient": patient.name,
            "medication": prescription.medication,
            "medication_amount": prescription.medication_amount,
            "status": prescription.status,
            "prescription_number": prescription.prescription_number
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['PUT'])
def update_prescription_status(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id)
    
    if not is_pharmacist(request.user):
        return Response({
            "error": "Only pharmacists can update prescription status."
        }, status=status.HTTP_403_FORBIDDEN)
    
    data = request.data
    new_status = data.get('status', prescription.status)

    if new_status == 'filled' and prescription.status == 'not_filled':
        inventory = get_object_or_404(Inventory, medicine=prescription.medication)
        if inventory.amount < int(prescription.medication_amount):
            return Response({
                "error": "Insufficient inventory to fill this prescription."
            }, status=status.HTTP_400_BAD_REQUEST)
        inventory.amount -= int(prescription.medication_amount)
        inventory.save()

        PrescriptionActivityLog.objects.create(
            pharmacist_name = request.user.username,
            prescription_number = prescription.prescription_number,
            patient = prescription.patient,
            medication = inventory,
            medication_amount = int(prescription.medication_amount),
            order_number = OrderInformation.objects.create(
                product_name = prescription.medication,
                product_id = inventory,
                product_amount = 0,  # Placeholder; adjust based on logic
                product_quantity = int(prescription.medication_amount),
                prescription_type = 'prescription'
            )
        )

    prescription.status = new_status
    prescription.save()

    return Response({
        "message": "Prescription status updated successfully",
        "prescription": {
            "status": prescription.status,
            "medication": prescription.medication,
            "patient": prescription.patient.name
        }
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def prescription_activity_log(request):
    logs = PrescriptionActivityLog.objects.all().order_by('-created_at')
    log_data = [{
        "pharmacist_name": log.pharmacist_name,
        "prescription_number": log.prescription_number,
        "patient": log.patient.name,
        "medication": log.medication.medicine,
        "medication_amount": log.medication_amount,
        "created_at": log.created_at,
        "order_number": log.order_number.id
    } for log in logs]

    return Response({"logs": log_data}, status=status.HTTP_200_OK)


@api_view(['GET'])
def check_inventory(request):
    if not is_pharmacist(request.user):
        return Response({
            "error": "Only pharmacists can check inventory."
        }, status=status.HTTP_403_FORBIDDEN)

    inventory_items = Inventory.objects.all()
    inventory_data = [{
        "medicine": item.medicine,
        "amount": item.amount,
        "expiration_date": item.expiration_date
    } for item in inventory_items]

    return Response({"inventory": inventory_data}, status=status.HTTP_200_OK)
