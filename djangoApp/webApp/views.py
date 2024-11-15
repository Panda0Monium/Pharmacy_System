from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime

from webApp.forms import UserRegisterForm, PharmacyStaffForm, PatientForm, PrescriptionForm
from webApp.models import Patient, User, UserType, Prescription, Inventory, PrescriptionActivityLog, UserType, OrderInformation
from rest_framework.permissions import IsAuthenticated

from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from axes.handlers.proxy import AxesProxyHandler
from datetime import date, datetime
from .forms import PasswordResetForm


#def is_pharmacist_or_manager(user):
#   return user.user_type == UserType.OWNER or user.is_staff


#def test_api(request):
#    return JsonResponse({'message': 'Django and Next.js are connected!'})


@api_view(['GET'])
def home(request):

    return render(request, 'webApp/home.html')
    expired_medications = Inventory.objects.filter(expiration_date__lt=date.today())

    context = {
        'expired_medications': expired_medications
    }
    
    return render(request, 'webApp/home.html', context)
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

def prescription(request):
    prescriptions = Prescription.objects.all() 
    return render(request, 'users/prescriptions.html', {'prescriptions': prescriptions}) 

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


def password_reset(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            old_password = form.cleaned_data['old_password']
            new_password = form.cleaned_data['new_password']
            
            try:
                user = User.objects.get(username=username)
                
                # Verify old password
                if user.check_password(old_password):
                    user.set_password(new_password)
                    user.save()
                    messages.success(request, 'Password successfully updated!')
                else:
                    messages.error(request, 'Old password is incorrect!')
            except User.DoesNotExist:
                messages.error(request, 'User not found with the provided username and email!')
    else:
        form = PasswordResetForm()
    
    return render(request, 'users/password_reset.html', {'form': form})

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
@login_required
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
def update_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        form = PatientForm(request.data, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('patient')
    
    form = PatientForm(instance=patient)
    return render(request, 'users/update-patient.html', {'form': form, 'patient': patient})





@api_view(['POST', 'DELETE'])
@login_required
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'DELETE':
        patient.delete()
        return Response({
            "error": "Only pharmacists or pharmacy managers can delete patient accounts."
        }, status=status.HTTP_403_FORBIDDEN)

    patient.delete()
    messages.success(request, f'Patient {patient.name} has been deleted successfully.')
    
    return redirect('patient')  


@login_required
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


@api_view(['GET', 'POST'])
def create_pharmacy_staff(request):

    if request.method == 'POST':
        form = PharmacyStaffForm(request.POST)
        if form.is_valid():
            staff_user = form.save(commit=False)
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
def delete_pharmacy_staff(request, staff_id):
    staff = get_object_or_404(User, id=staff_id)

    if request.method == 'POST' or request.method == 'DELETE':
        staff.delete()
        messages.success(request, 'Pharmacy staff member deleted successfully.')
        return redirect('staff')

    return render(request, 'users/delete-pharmacy-staff.html', {'staff': staff})

@api_view(['POST'])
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


@login_required
@api_view(['POST'])
def unlock_account(request, user):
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
    try:
        data = request.data
        medicine = data['medicine']
        amount = data['amount']
        expiration_date = data['expiration_date']
        
        inventory_item = Inventory(
            medicine=medicine,
            amount=amount,
            expiration_date=expiration_date
        )
        inventory_item.save()
        
        return Response({
            'message': 'Inventory item added successfully!',
            'inventory_item_id': inventory_item.id
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT'])
def update_inventory_item(request, item_id):
    data = request.data
    
    try:
        inventory_item = get_object_or_404(Inventory, id=item_id)
        inventory_item.medicine = data['medicine']
        inventory_item.amount = data['amount']
        inventory_item.expiration_date = data['expiration_date']
        inventory_item.save()

        return Response({
            'message': 'Inventory item updated successfully!',
            'inventory_item_id': inventory_item.id
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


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



@api_view(['POST', 'GET'])
def new_prescription(request):
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        
        if form.is_valid():
            data = form.cleaned_data
            try:
                # Patient is now pulled directly from the form
                patient = data['patient']  # This is the actual Patient object
                
                # Create and save the new prescription
                new_prescription = Prescription(
                    patient=patient,
                    medication=data['medication'],
                    medication_amount=data['medication_amount'],
                    status="not_filled"
                )
                new_prescription.save()
                
                # Generate a unique prescription number
                new_prescription.prescription_number = f"RX-{new_prescription.id:05d}"
                new_prescription.save()

                # # Fetch inventory and order details based on medication
                # inventory = Inventory.objects.get(medicine=data['medication'])
                # order = OrderInformation.objects.get(product_name=data['medication'])
                
                # # Create the activity log
                # PrescriptionActivityLog.objects.create(
                #     pharmacist_name=data.get('pharmacist_name', 'Unknown'),
                #     prescription_number=new_prescription.prescription_number,
                #     patient=patient,
                #     medication=inventory,
                #     medication_amount=data['medication_amount'],
                #     created_at=now(),
                #     updated_at=now(),
                #     order_number=order
                # )
                
                return redirect('prescription')
            
            except Patient.DoesNotExist:
                return Response({"error": "Patient not found"}, status=status.HTTP_404_NOT_FOUND)
            # except Inventory.DoesNotExist:
            #     return Response({"error": "Medication inventory not found"}, status=status.HTTP_404_NOT_FOUND)
            # except OrderInformation.DoesNotExist:
            #     return Response({"error": "Order information not found"}, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response({"error": form.errors}, status=status.HTTP_400_BAD_REQUEST)
    
    else:
        # Handle GET request: Render the form for creating a prescription
        form = PrescriptionForm()
        return render(request, 'users/create-prescription.html', {'form': form})

@api_view(['GET', 'POST'])
def edit_prescription(request, prescription_number):
    prescription = get_object_or_404(Prescription, prescription_number=prescription_number)

    if request.method == 'POST':
        form = PrescriptionForm(request.POST, instance=prescription)
        if form.is_valid():
            form.save()
            return redirect('prescription')
    else:
        form = PrescriptionForm(instance=prescription)

    return render(request, 'users/update-prescription.html', {'form': form, 'prescription': prescription})

@api_view(['GET', 'POST', 'DELETE'])
def delete_prescription(request, prescription_number):
    try:
        prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
        prescription.delete()
        
        messages.success(request, "Prescription deleted successfully!")
        return redirect('prescription') 

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('prescription')

@api_view (['GET', 'POST'])
def update_medication_amount(request, prescription_number):
    if request.method == 'POST':
        data = request.data
        try:
            # update prescription
            prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
            prescription.medication_amount = data['medication_amount']
            prescription.save()
            # update log
            log = get_object_or_404(PrescriptionActivityLog, prescription_number=prescription.prescription_number)
            log.updated_at = datetime.now()
            log.save()

            redirect(prescription)
            return JsonResponse({'message': 'Prescription updated successfully!'}, status=200)
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else: 
        form = PrescriptionForm()
        return render(request, 'users/update-prescription.html')    


        
# # @api_view(['GET', 'POST'])
# # def fill_prescription(request, prescription_number):
#     if request.method == 'GET':
#         try:
#             prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
#             amount_required = int(prescription.medication_amount)
#             # inventory = Inventory.objects.filter(medicine=prescription.medication)
#             # available_medication = sum(item.amount for item in inventory)
            
#             # Return prescription details and whether there's enough inventory
#             response_data = {
#                 "prescription_number": prescription.prescription_number,
#                 "medication": prescription.medication.name,  # Assuming medication has a name attribute
#                 "amount_required": amount_required,
#                 # "available_medication": available_medication,
#                 # "can_be_filled": available_medication >= amount_required,
#                 "status": prescription.status
#             }
#             return Response(response_data, status=status.HTTP_200_OK)
        
#         except Exception as e:
# @api_view(['GET', 'POST'])
# def fill_prescription(request, prescription_number):
#     try:
#         # Retrieve the prescription object by prescription_number
#         prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
        
#         # Check if the prescription is already filled
#         if prescription.status == 'filled':
#             return JsonResponse({"error": "Prescription is already filled."}, status=status.HTTP_400_BAD_REQUEST)
            

        
#         # Check if there's enough inventory
#         inventory = Inventory.objects.filter(medicine=prescription.medication).order_by('expiration_date')
#         available_medication = sum(item.amount for item in inventory)
        
#         if available_medication < int(prescription.medication_amount):
#             return Response({"error": "Not enough inventory to fill."}, status=status.HTTP_400_BAD_REQUEST)
        
#         # Fulfill the prescription by decrementing inventory amounts
#         amount = int(prescription.medication_amount)
#         for item in inventory:
#             if amount <= 0:
#                 break
#             if amount >= item.amount:
#                 amount -= item.amount
#                 item.delete()
#             else:
#                 item.amount -= amount
#                 item.save()
#                 amount = 0
        
#         # Update the prescription status to 'filled'
#         prescription.status = 'filled'
#         prescription.save()
        
#         # Optionally, create a log entry for filling the prescription
#         PrescriptionActivityLog.objects.create(
#             prescription_number=prescription.prescription_number,
#             patient=prescription.patient,
#             medication=prescription.medication,
#             medication_amount=prescription.medication_amount,
#             status=prescription.status,  # New status after filling
#             created_at=datetime.now(),
#             updated_at=datetime.now(),
#             pharmacist_name=request.data.get('pharmacist_name', 'Unknown')  # Assuming pharmacist name is passed
#         )
        
#         # Return success response
#         redirect(prescription)
#         return Response({"message": "Prescription marked as filled successfully."}, status=status.HTTP_200_OK)

#     except Prescription.DoesNotExist:
#         redirect(prescription)
#         return Response({"error": "Prescription not found."}, status=status.HTTP_404_NOT_FOUND)
#     except Exception as e:
#         return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET', 'POST'])
def fill_prescription(request, prescription_number):
    try:
        prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
        if prescription.status == 'filled':
            messages.error(request, "Prescription is already filled.")
            return redirect('prescription', prescription_number=prescription_number)

        prescription.status = "filled"
        prescription.save()

        messages.success(request, "Prescription filled up successfully!")
        return redirect('prescription')

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('prescription')

@api_view(['GET', 'POST'])
def pick_up_prescription(request, prescription_number):
    try:
        prescription = get_object_or_404(Prescription, prescription_number=prescription_number)
        if prescription.status != 'filled':
            messages.error(request, "Prescription is not filled.")
            return redirect('prescription', prescription_number=prescription_number)

        prescription.status = "picked_up"
        prescription.save()

        messages.success(request, "Prescription picked up successfully!")
        return redirect('prescription')

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('prescription')
