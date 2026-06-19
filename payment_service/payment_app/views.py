from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import transaction
from .models import Payment

# Single Responsibility Principle: Each function has a single responsibility
# Open/Closed Principle: Functions are open for extension but closed for modification
# Dependency Inversion Principle: High-level modules don't depend on low-level modules, both depend on abstractions

@csrf_exempt
@require_http_methods(["POST"])
def payment_made(request, user_id, total_cost, mop):
    """
    Process a payment for a user.

    Args:
    - user_id (int): The ID of the user making the payment
    - total_cost (float): The total cost of the payment
    - mop (str): The mode of payment

    Returns:
    - JsonResponse: A JSON object containing a success message and the new order number
    """
    try:
        with transaction.atomic():
            new_order_no = get_new_order_number(user_id)
            create_payment(user_id, new_order_no, mop, total_cost)

        return JsonResponse({
            "message": "Payment has been successfully processed",
            "order_no": new_order_no
        }, status=201)
    except Exception as e:
        return JsonResponse({
            "error": "An error occurred while processing the payment",
            "details": str(e)
        }, status=500)

def get_new_order_number(user_id):
    """
    Generate a new order number for a user.

    Args:
    - user_id (int): The ID of the user

    Returns:
    - int: The new order number
    """
    user_payments_count = Payment.objects.filter(user_id=user_id).count()
    return user_payments_count + 1

def create_payment(user_id, order_no, mode_of_payment, amount):
    """
    Create a new payment record.

    Args:
    - user_id (int): The ID of the user making the payment
    - order_no (int): The order number
    - mode_of_payment (str): The mode of payment
    - amount (float): The payment amount

    Returns:
    - Payment: The created Payment object
    """
    return Payment.objects.create(
        user_id=user_id,
        order_no=order_no,
        mode_of_payment=mode_of_payment,
        amount=amount,
        payment_status="Successful"
    )

@require_http_methods(["GET"])
def payments(request, user_id):
    """
    Retrieve all payments for a specific user.

    Args:
    - user_id (int): The ID of the user

    Returns:
    - JsonResponse: A JSON array containing payment details for the user
    """
    try:
        user_payments = get_user_payments(user_id)
        payments_list = [create_payment_dict(payment) for payment in user_payments]
        return JsonResponse(payments_list, safe=False)
    except Exception as e:
        return JsonResponse({
            "error": "An error occurred while retrieving payments",
            "details": str(e)
        }, status=500)

def get_user_payments(user_id):
    """
    Retrieve all payments for a user, ordered by order number.

    Args:
    - user_id (int): The ID of the user

    Returns:
    - QuerySet: A queryset of Payment objects
    """
    return Payment.objects.filter(user_id=user_id).order_by("order_no")

def create_payment_dict(payment):
    """
    Create a dictionary representation of a payment.

    Args:
    - payment (Payment): A Payment object

    Returns:
    - dict: A dictionary containing payment details
    """
    return {
        "order_no": payment.order_no,
        "amount": payment.amount
    }