from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import UserProfile, Address
import requests
import logging
import socket

logger = logging.getLogger(__name__)

# Single Responsibility Principle: Each function has a single responsibility
# Open/Closed Principle: Functions are open for extension but closed for modification
# Dependency Inversion Principle: High-level modules don't depend on low-level modules, both depend on abstractions

def register_user(request):
    """
    Handle user registration.
    """
    if request.user.is_authenticated:
        return redirect(product_list)

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        pass1 = request.POST.get("pass1")
        pass2 = request.POST.get("pass2")
        phone_number = request.POST.get("phone_number")

        # Validate user input
        if not _validate_registration(request, username, email, pass1, pass2, phone_number):
            return redirect(register_user)

        # Create user and profile
        user = User.objects.create(username=username, email=email)
        user.set_password(pass1)
        user.save()
        UserProfile.objects.create(user=user, phone_number=phone_number)
        
        messages.success(request, "Account created successfully")
        return redirect(sign_in)

    return render(request, "auth/register.html")

def _validate_registration(request, username, email, pass1, pass2, phone_number):
    """
    Validate user registration input.
    """
    if User.objects.filter(username=username).exists():
        messages.error(request, "This username has already been taken")
        return False

    if pass1 != pass2:
        messages.error(request, "Passwords do not match")
        return False

    if User.objects.filter(email=email).exists():
        messages.error(request, "This email already exists")
        return False

    if UserProfile.objects.filter(phone_number=phone_number).exists():
        messages.error(request, "This phone number is already registered with a different account")
        return False

    return True

def sign_in(request):
    """
    Handle user sign-in.
    """
    if request.user.is_authenticated:
        return redirect(product_list)

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = _get_user_by_email(request, email)
        if not user:
            return redirect(sign_in)

        if _authenticate_user(request, user, password):
            login(request, user)
            return redirect(product_list)
        
    return render(request, "auth/login.html")

def _get_user_by_email(request, email):
    """
    Get user by email or show error message.
    """
    try:
        return User.objects.get(email=email)
    except User.DoesNotExist:
        messages.error(request, "The email-id is not registered with us")
        return None

def _authenticate_user(request, user, password):
    """
    Authenticate user with given credentials.
    """
    authenticated_user = authenticate(username=user.username, password=password)
    if authenticated_user is None:
        messages.error(request, "Wrong password, Please try again")
        return False
    return True

@login_required
def signout(request):
    """
    Handle user sign-out.
    """
    logout(request)
    return redirect(sign_in)


def product_list(request):
    """
    Fetch and display product list.
    """
    products = _fetch_data_from_service("product_service", 8001, "/api/products/")
          
    categories = []
    for product in products:
        temp = product.get('category')
        if temp not in categories:
            categories.append(temp)

    return render(request, "product/product_list.html", {"products": products,'categories':categories})

def filtered_list(request):
    products = _fetch_data_from_service("product_service", 8001, "/api/products/")
    categories = []

    for product in products:
        temp = product.get('category')
        if temp not in categories:
            categories.append(temp)
    
    category = request.POST.get('category')
    items = []
    for product in products:
        temp = product.get('category')
        if temp == category:
            items.append(product)
    
    return render(request, 'product/product_list.html',{'products':items, 'categories':categories})  

def searched_list(request):
    products = _fetch_data_from_service("product_service", 8001, "/api/products/")
    categories = []

    for product in products:
        temp = product.get('category')
        if temp not in categories:
            categories.append(temp)

    keyword = request.POST.get('search')
    items = []
    for product in products:
        name = product.get('name')
        description = product.get('description')
        if (keyword in name) or (keyword in description):
            items.append(product)
    
    return render(request, 'product/product_list.html',{'products':items, 'categories':categories})

def product_detail(request, product_id):
    """
    Fetch and display product details.
    """
    product = _fetch_data_from_service("product_service", 8001, f"/product/{product_id}")
    return render(request, "product/product_detail.html", {"product": product})

@login_required
def view_cart(request):
    """
    Fetch and display user's cart.
    """
    cart_items = _fetch_data_from_service("cart_service", 8002, f"/api/cart/{request.user.id}")
    items, total_cost = _calculate_cart_totals(cart_items)
    return render(request, "cart/cart.html", {
        "cart_items": cart_items,
        "items": items,
        "total_cost": total_cost
    })

def _calculate_cart_totals(cart_items):
    """
    Calculate total items and cost in the cart.
    """
    items = sum(item.get("quantity", 0) for item in cart_items)
    total_cost = sum(item.get("quantity", 0) * float(item.get("cost", 0)) for item in cart_items)
    return items, total_cost

@login_required
def add_to_cart(request, product_id):
    """
    Add a product to the user's cart.
    """
    _post_to_service("cart_service", 8002, f"/api/add_to_cart/{request.user.id}/{product_id}/")
    return redirect(product_detail, product_id=product_id)

@login_required
def add_to_cart_fromcart(request, product_id):
    """
    Add a product to the user's cart from the cart page.
    """
    _post_to_service("cart_service", 8002, f"/api/add_to_cart/{request.user.id}/{product_id}/")
    return redirect(view_cart)

@login_required
def remove_item(request, product_id):
    """
    Remove an item from the user's cart.
    """
    _post_to_service("cart_service", 8002, f"/api/remove_item/{request.user.id}/{product_id}/")
    return redirect(view_cart)

@login_required
def payment(request, total_cost):
    """
    Display payment page with user's addresses.
    """
    addresses = Address.objects.filter(user=request.user)
    return render(request, "payment/payment.html", {
        "total_cost": float(total_cost),
        "addresses": addresses
    })

@login_required
def profile(request):
    """
    Display user's profile and addresses.
    """
    profile = UserProfile.objects.get(user=request.user)
    addresses = Address.objects.filter(user=request.user)
    return render(request, "user/profile.html", {
        "user": request.user,
        "profile": profile,
        "addresses": addresses
    })

@login_required
def add_address(request):
    """
    Handle adding a new address for the user.
    """
    if request.method == "POST":
        Address.objects.create(
            user=request.user,
            address_line1=request.POST.get("address_line_1"),
            address_line2=request.POST.get("address_line_2"),
            pin_code=request.POST.get("pincode"),
            city=request.POST.get("city"),
            state=request.POST.get("state")
        )
        return redirect(profile)
    return render(request, "user/address.html")

@login_required
def delete_address(request, address_id):
    """
    Delete a user's address.
    """
    Address.objects.get(id=address_id).delete()
    return redirect(profile)

@login_required
def pay(request, total_cost):
    """
    Handle payment process and order creation.
    """
    mop = request.POST.get("payment_mode")
    order_no = _process_payment(request.user.id, total_cost, mop)
    _clear_cart_and_update_stock(request.user.id, order_no)
    return render(request, "order/order_done.html")

def _process_payment(user_id, total_cost, payment_mode):
    """
    Process payment and return order number.
    """
    payment_response = _post_to_service("payment_service", 8003, f"/api/paid/{user_id}/{total_cost}/{payment_mode}/")
    return payment_response.get("order_no")

def _clear_cart_and_update_stock(user_id, order_no):
    """
    Clear user's cart, update product stock, and store order details.
    """
    order_items = _post_to_service("cart_service", 8002, f"/api/clear_cart/{user_id}/")
    for item in order_items:
        product_id, quantity = item.get("product_id"), item.get("quantity")
        _post_to_service("product_service", 8001, f"/api/restocking/{product_id}/{quantity}/")
        _post_to_service("order_service", 8004, f"/api/store_order/{user_id}/{order_no}/{product_id}/{quantity}")

@login_required
def orders(request):
    """
    Display user's order history.
    """
    payments = _fetch_data_from_service("payment_service", 8003, f"/api/payments/{request.user.id}")
    order_response = _fetch_data_from_service("order_service", 8004, f"/api/orders/{request.user.id}")
    products_details = _fetch_product_details(order_response)
    orders = _group_orders(order_response)
    
    return render(request, "user/orders.html", {
        "products": products_details,
        "orders": orders,
        "payments": payments
    })

def _fetch_product_details(order_response):
    """
    Fetch details for products in orders.
    """
    products_details = []
    product_ids = set(order.get("product_id") for order in order_response)
    for product_id in product_ids:
        product = _fetch_data_from_service("product_service", 8001, f"/product/{product_id}")
        product["cost"] = float(product.get("cost", 0))
        products_details.append(product)
    return products_details

def _group_orders(order_response):
    """
    Group order items by order number.
    """
    orders = []
    current_order = []
    current_order_no = 1
    for order in order_response:
        if order.get("order_no") == current_order_no:
            current_order.append(order)
        else:
            orders.append(current_order)
            current_order = [order]
            current_order_no += 1
    orders.append(current_order)
    return orders

def _fetch_data_from_service(service_name, port, endpoint):
    """
    Fetch data from a microservice.
    """
    service_ip = socket.gethostbyname(service_name)
    url = f"http://{service_ip}:{port}{endpoint}"
    response = requests.get(url, timeout=5)
    return response.json()

def _post_to_service(service_name, port, endpoint):
    """
    Send POST request to a microservice.
    """
    service_ip = socket.gethostbyname(service_name)
    url = f"http://{service_ip}:{port}{endpoint}"
    response = requests.post(url, timeout=5)
    return response.json()