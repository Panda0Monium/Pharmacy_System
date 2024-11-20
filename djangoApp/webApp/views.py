from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.views.generic import ListView
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime

from webApp.forms import UserRegisterForm, PharmacyStaffForm, PatientForm, OrderInformationForm, InventoryForm, PaymentInformationForm, CollectSignatureForm, PrescriptionForm
from webApp.models import Patient, User, UserType, Prescription, Inventory, PrescriptionActivityLog, UserType, OrderInformation, TransactionType, Transaction


from django.http import JsonResponse
from axes.handlers.proxy import AxesProxyHandler
from datetime import date, datetime, timedelta
from .forms import PasswordResetForm
from .utils import is_user
from .utils import add_transaction


@api_view(['GET'])
def home(request):
    #return render(request, 'webApp/home.html')
    expired_medications = Inventory.objects.filter(expiration_date__lt=date.today())

    expired = {
        'expired_medications': expired_medications
    }
    
    return render(request, 'webApp/home.html', expired)


def about(request):
    return render(request, 'webApp/about.html')


def profile(request):
    return render(request, 'users/profile.html')


def dashboard(request):
    # expired medication alert
    expired_medications = Inventory.objects.filter(expiration_date__lt=date.today())

    # medications close to expiring alert
    today = date.today()
    thirty_days_from_today = today + timedelta(days=30)
    expiring_medications = Inventory.objects.filter(expiration_date__gte=today, expiration_date__lt=thirty_days_from_today)

    # low stock alert
    inventory = Inventory.objects.filter(amount__lt=10)

    # variable to pass through alert information
    context = {
        'expired_medications': expired_medications,
        'expiring_soon': expiring_medications,
        'low_stock': inventory
    }
    
    return render(request, 'users/dashboard.html', context)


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


def confirm_delete_staff(request, user_id):
    user = get_object_or_404(User, id=user_id)
    return render(request, 'users/delete-patient.html', {'patient': patient})


def delete_expired_items(request):
    expired_medicine  = Inventory.objects.filter(expiration_date__lt= date.today())
    message = "The following expired medicines have been removed: "
    em_names = []
    for inventory_item in expired_medicine:
        em_names.append(inventory_item.medicine)
        inventory_item.delete()
        add_transaction(TransactionType.INVENTORY_REMOVE, f"{inventory_item} removed from inventory")
    message = message + ','.join(em_names)
    messages.success(request,message)
    return redirect('check_inventory')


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


@is_user({UserType.MANAGER})
@api_view(['GET', 'POST'])
def create_pharmacy_staff(request):
<<<<<<< djangoApp/webApp/views.py

=======
>>>>>>> djangoApp/webApp/views.py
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


@is_user({UserType.MANAGER})
@api_view(['POST','GET'])
def unlock_account(request):
    if request.method == 'POST':
        user = request.data.get('user', None)
        try:
            AxesProxyHandler.reset_attempts(username=user)
            return JsonResponse({"message": f"Login attempts for {user} have been reset."}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    else:
        return render(request, 'users/unlock.html')    


@api_view(['POST','GET'])
def add_inventory_item(request):
    if request.method == 'POST':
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
            add_transaction(TransactionType.INVENTORY_ADD,f"New inventory item {inventory_item} added")
            #return Response({
            #    'message': 'Inventory item added successfully!',
            #    'inventory_item_id': inventory_item.id
            #}, status=status.HTTP_201_CREATED)
            return redirect('check_inventory')
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    else:
        form = InventoryForm()
        return render(request, 'webApp/add_inventory.html', {'form': form})


@api_view(['PUT'])
def update_inventory_item(request, item_id):
    data = request.data
    
    try:
        inventory_item = get_object_or_404(Inventory, id=item_id)
        inventory_item.medicine = data['medicine']
        inventory_item.amount = data['amount']
        inventory_item.expiration_date = data['expiration_date']
        inventory_item.save()
        add_transaction(TransactionType.INVENTORY_UPDATE, f"Inventory item updated {inventory_item}")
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


@is_user({UserType.PHARMACIST})
@api_view(['GET'])
def check_inventory(request):
    inventory_items = Inventory.objects.all()
    inventory_data = [{
        "medicine": item.medicine,
        "amount": item.amount,
        "expiration_date": item.expiration_date,
        "id": item.id
    } for item in inventory_items]
    context = {'inventory': inventory_data, 'today' : date.today()}
    return render(request,"webApp/inventory.html",context=context)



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
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view (['POST'])
def update_medication_amount(request):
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


@is_user({UserType.PHARMACIST})
@api_view(['POST'])
def fill_prescription(request):
    if request.method == 'POST':
        data = request.data
        try:
            prescription = get_object_or_404(Prescription, prescription_number=data['prescription_number'])
            amount = int(prescription.medication_amount)
            # check if there's enough inventory
            inventory = Inventory.objects.filter(medicine = prescription.medication)
            available_medication = 0
            for item in inventory:
                available_medication += item.amount
            
            if available_medication >= amount:            
                # find and update inventory
                while (amount != 0):
                    inventory = Inventory.objects.filter(medicine=prescription.medication).order_by('expiration_date').first()
                    if (amount > inventory.amount):
                        amount = amount - inventory.amount
                        inventory.delete()
                    else:
                        inventory.amount = inventory.amount - amount
                        inventory.save()
                        amount = 0
                
                # update prescription status
                prescription.status = "filled"
                prescription.save()
                # update log
                log = get_object_or_404(PrescriptionActivityLog, prescription_number=prescription.prescription_number)
                log.medication = inventory
                log.updated_at = datetime.now()
                log.save()
                return JsonResponse({'message': 'Prescription filled successfully!'}, status=200)
            else:
                return JsonResponse({'message': 'Not enough inventory to fill.'}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def pick_up_prescription(request):
    if request.method == 'POST':
        data = request.data
        try:
            # update prescription
            prescription = get_object_or_404(Prescription, prescription_number=data['prescription_number'])
            prescription.status = "picked_up"
            prescription.save()
            # make order
            log = get_object_or_404(PrescriptionActivityLog, prescription_number=prescription.prescription_number)
            order = OrderInformation(
                product_name = prescription.medication,
                product_id = log.medication,
                product_amount = data['product_amount'],
                product_quantity = prescription.medication_amount,
                prescription_type = "Prescription"
            )
            order.save()
            # update log
            log.updated_at = datetime.now()
            log.order_number = order
            log.save()
            return JsonResponse({'message': 'Prescription picked up successfully!'}, status=200)
        
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


@is_user({UserType.MANAGER})
@api_view(['GET', 'POST'])
def order_medicine(request):
    if request.method == 'POST':
        form = OrderInformationForm(request.POST)

        if form.is_valid():
            product_name = form.cleaned_data['product_name']
            product_amount = form.cleaned_data['product_amount']
            product_quantity = form.cleaned_data['product_quantity']
            prescription_type = form.cleaned_data['prescription_type']
            message  = f"Sucessfull order made for {product_quantity} units of {product_name} for ${product_amount} for prescription {prescription_type}"

            add_transaction(TransactionType.PURCHASE,message)
            return redirect('order_success') 

    else:
        form = OrderInformationForm()

    return render(request, 'users/order-medicine.html', {'form': form})


def order_success(request):
    return render(request, 'users/order-success.html')


@api_view(['POST','GET'])
def add_to_cart(request, item_id):
    if request.method == 'POST':
        data = request.data
        form = OrderInformationForm(request.POST)
        
        inventory = get_object_or_404(Inventory, id=item_id)

        item = OrderInformation(
            product_name=data['product_name'],
            product_id=inventory,
            product_amount=data['product_amount'],
            product_quantity=data['product_quantity'],
            prescription_type=data['prescription_type']
        )
        item.save()

        if form.is_valid():
            return redirect('item_added_success')

    else:
        form = OrderInformationForm()
        return render(request, 'webApp/add-to-cart.html', {'form': form})
    

def item_added_success(request):
    return render(request, 'webApp/item-added-success.html')


class TransactionListView(ListView):
    model =  Transaction
    context_object_name = 'transactions'
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filter to include only inventory-related transactions
        filter_inventory = self.request.GET.get('filter_inventory') == 'on'
        if filter_inventory:
            queryset = queryset.filter(transaction_type__startswith="inventory_")

        # Handle date range filtering
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        if start_date:
            try:
                start_date = datetime.strptime(start_date, '%Y-%m-%d')
                queryset = queryset.filter(created_at__gte=start_date)
            except ValueError:
                pass  # Handle invalid date format if necessary

        if end_date:
            try:
                end_date = datetime.strptime(end_date, '%Y-%m-%d')
                # Set end_date to the end of the day to include all transactions on that day
                end_date = timezone.make_aware(end_date).replace(hour=23, minute=59, second=59)
                queryset = queryset.filter(created_at__lte=end_date)
            except ValueError:
                pass  # Handle invalid date format if necessary

        return queryset


def checkout(request):
    orders = OrderInformation.objects.all()
    grand_total = sum(order.product_amount * order.product_quantity for order in orders)
    
    if request.method == 'POST':
        form = CollectSignatureForm(request.POST)
        if form.is_valid():
            return redirect('payment')
    else:
        form = CollectSignatureForm()

    return render(request, 'users/checkout.html', {
        'orders': orders,
        'grand_total': grand_total,
        'form': form
    })


def payment(request):
    orders = OrderInformation.objects.all()  
    grand_total = sum(order.product_amount * order.product_quantity for order in orders)

    if request.method == 'POST':
        form = PaymentInformationForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            card_number = form.cleaned_data["card_number"][-4:]
            payment_info = f"card ending with {card_number}"
            message = f"{first_name} {last_name} successfully placed an order of amount {grand_total} via " + payment_info
            add_transaction(TransactionType.PURCHASE, message)
            return render(request, 'users/payment-success.html', {'grand_total': grand_total})
    else:
        form = PaymentInformationForm()

    return render(request, 'users/payment.html', {'form': form, 'grand_total': grand_total})


def payment_success(request):
    return render(request, 'users/payment-success.html')


def generate_receipt(request):
    orders = OrderInformation.objects.all()

    order_data = []
    grand_total = 0

    for order in orders:
        item_total = order.product_amount * order.product_quantity
        grand_total += item_total

        order_data.append({
            'product_name': order.product_name,
            'product_id': order.product_id.id,
            'product_amount': order.product_amount, 
            'product_quantity': order.product_quantity,
            'prescription_type': order.prescription_type,
            'item_total': item_total
        })

    context = {
        'orders': order_data,
        'grand_total': grand_total
    }

    return render(request, 'users/generate-receipt.html', context)
