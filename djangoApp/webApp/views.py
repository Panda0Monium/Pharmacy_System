from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from django.views.generic import ListView
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from webApp.forms import UserRegisterForm
from webApp.models import Patient, User, UserType, Prescription, Inventory, PrescriptionActivityLog, UserType, OrderInformation
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from axes.handlers.proxy import AxesProxyHandler
from datetime import date

# def test_api(request):
#    return JsonResponse({'message': 'Django and Next.js are connected!'})


@api_view(['GET'])
def home(request):
    expired_medications = Inventory.objects.filter(expiration_date__lt=date.today())

    context = {
        'expired_medications': expired_medications
    }
    
    return render(request, 'webApp/home.html', context)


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

@api_view(['GET'])
def dashboard(request):
    return Response({
        "message": "Welcome to the Pharmacy Management System Dashboard"
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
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
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'DELETE':
        patient.delete()
        return Response({
            "message": "Patient account deleted successfully"
        }, status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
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


@api_view(['POST','GET'])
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
    else:
        prescriptions = Prescription.objects.filter(patient=patientID).values()
        patient = get_object_or_404(Patient, id=patientID)
        context = {'prescriptions' : [x for x in prescriptions], 'patient_name':patient.name}
        return render(request,'webApp/prescription.html',context=context)

class PrescriptionListView(ListView):
    model = Prescription
    template_name = 'webApp/prescription.html'
    context_object_name = 'prescriptions'

    def get_queryset(self):
        patient_id = self.kwargs.get('patientID')
        patient = Patient.objects.get(pk=patient_id)
        return patient.prescriptions.all()

@api_view(['POST','GET'])
def unlock_account(request, user=None):
    if request.method == 'POST':

        try:
            AxesProxyHandler.reset_attempts(username=user)
            return JsonResponse({"message": f"Login attempts for {user} have been reset."}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    else:
        return render(request, 'users/unlock.html')    


@api_view(['POST'])
def add_inventory_item(request):
    print("Received data:", request.data)  # Log the incoming request data

    medicine = request.data.get("medicine")
    amount = request.data.get("amount")
    expiration_date = request.data.get("expiration_date")

    # Log the extracted fields for further debugging
    print(f"Extracted medicine: '{medicine}', amount: '{amount}', expiration_date: '{expiration_date}'")

    if not medicine:
        return Response({"error": "The 'medicine' field is required."}, status=status.HTTP_400_BAD_REQUEST)
    
    if amount is None:  
        return Response({"error": "The 'amount' field is required."}, status=status.HTTP_400_BAD_REQUEST)
    
    if expiration_date is None: 
        return Response({"error": "The 'expiration_date' field is required."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        new_item = Inventory.objects.create(
            medicine=medicine,
            amount=amount,
            expiration_date=expiration_date
        )
        
        return Response({
            "medicine": new_item.medicine,
            "amount": new_item.amount,
            "expiration_date": new_item.expiration_date
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

def update_inventory(request, inventory_id):
    inventory_item = get_object_or_404(Inventory, id=inventory_id)
    if request.method == 'POST':
        data = request.POST  
        try:
            inventory_item.medicine = data['medicine']
            inventory_item.amount = data['amount']
            inventory_item.expiration_date = data['expiration_date']
            inventory_item.save()
            return JsonResponse({'message': 'Inventory updated successfully!'}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=405)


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
    
    inventory_items = Inventory.objects.all()
    inventory_data = [{
        "medicine": item.medicine,
        "amount": item.amount,
        "expiration_date": item.expiration_date
    } for item in inventory_items]

    return Response({"inventory": inventory_data}, status=status.HTTP_200_OK)