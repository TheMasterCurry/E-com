from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import requests
import socket
from .models import Cart

# Single Responsibility Principle: Each function has a single responsibility
# Open/Closed Principle: Functions are open for extension but closed for modification
# Dependency Inversion Principle: High-level modules don't depend on low-level modules, both depend on abstractions

def get_product_service_url():
    """
    Get the URL for the product service.
    """
    product_service_ip = socket.gethostbyname("product_service")
    return f"http://{product_service_ip}:8001"

def fetch_product_details(product_ids):
    """
    Fetch product details from the product service.
    """
    url = f"{get_product_service_url()}/api/products/"
    response = requests.get(url, timeout=5)
    products = response.json()
    return {product["id"]: product for product in products if product["id"] in product_ids}

@swagger_auto_schema(
    method="get",
    operation_description="View cart for a user",
    manual_parameters=[
        openapi.Parameter(
            "id", openapi.IN_PATH, description="User ID", type=openapi.TYPE_INTEGER
        ),
    ],
    responses={200: "Returns the cart items"},
)
@api_view(["GET"])
def view_cart_api(request, id):
    """
    API endpoint to view the cart for a user.
    """
    items = Cart.objects.filter(user_id=id).values("product_id", "quantity")

    if not items.exists():
        return JsonResponse([], safe=False)

    product_ids = [item["product_id"] for item in items]
    product_details = fetch_product_details(product_ids)

    cart_list = []
    for item in items:
        product = product_details.get(item["product_id"])
        if product:
            product_copy = product.copy()
            product_copy["quantity"] = item["quantity"]
            cart_list.append(product_copy)

    return JsonResponse(cart_list, safe=False)

@swagger_auto_schema(
    method="post",
    operation_description="Add item to cart",
    manual_parameters=[
        openapi.Parameter(
            "user_id", openapi.IN_PATH, description="User ID", type=openapi.TYPE_INTEGER
        ),
        openapi.Parameter(
            "product_id",
            openapi.IN_PATH,
            description="Product ID",
            type=openapi.TYPE_INTEGER,
        ),
    ],
    responses={200: "Returns a success message and updated quantity"},
)
@api_view(["POST"])
def add_to_cart_api(request, user_id, product_id):
    """
    API endpoint to add an item to the cart.
    """
    cart_item, created = Cart.objects.get_or_create(
        user_id=user_id, product_id=product_id
    )
    
    product_detail = fetch_product_detail(product_id)
    
    if not created and product_detail["quantity"] > cart_item.quantity:
        cart_item.quantity += 1
    elif created:
        cart_item.quantity = 1
    
    cart_item.save()

    return JsonResponse(
        {"message": "Item added to cart successfully", "quantity": cart_item.quantity}
    )

def fetch_product_detail(product_id):
    """
    Fetch details for a single product.
    """
    url = f"{get_product_service_url()}/product/{product_id}"
    response = requests.get(url, timeout=5)
    return response.json()

@swagger_auto_schema(
    method="post",
    operation_description="Remove item from cart",
    manual_parameters=[
        openapi.Parameter(
            "user_id", openapi.IN_PATH, description="User ID", type=openapi.TYPE_INTEGER
        ),
        openapi.Parameter(
            "product_id",
            openapi.IN_PATH,
            description="Product ID",
            type=openapi.TYPE_INTEGER,
        ),
    ],
    responses={200: "Returns a success message and updated quantity"},
)
@api_view(["POST"])
def remove_item_api(request, user_id, product_id):
    """
    API endpoint to remove an item from the cart.
    """
    try:
        cart_item = Cart.objects.get(user_id=user_id, product_id=product_id)
    except Cart.DoesNotExist:
        return JsonResponse({"error": "Item not found in cart"}, status=404)

    cart_item.quantity -= 1
    if cart_item.quantity == 0:
        cart_item.delete()
        quantity = 0
    else:
        cart_item.save()
        quantity = cart_item.quantity

    return JsonResponse(
        {
            "message": "Item successfully removed from the cart",
            "quantity": quantity,
        }
    )

@swagger_auto_schema(
    method="post",
    operation_description="Clear the cart",
    manual_parameters=[
        openapi.Parameter(
            "user_id", openapi.IN_PATH, description="User ID", type=openapi.TYPE_INTEGER
        ),
    ],
    responses={200: "Returns the cleared cart items"},
)
@api_view(["POST"])
@csrf_exempt
def clear_cart_api(request, user_id):
    """
    API endpoint to clear the cart and return the cleared items.
    """
    cart_items = Cart.objects.filter(user_id=user_id)
    cleared_items = [
        {
            "product_id": item.product_id,
            "user_id": item.user_id,
            "quantity": item.quantity,
        }
        for item in cart_items
    ]
    cart_items.delete()
    return JsonResponse(cleared_items, safe=False)