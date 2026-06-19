import logging
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Product

# Single Responsibility Principle: Each function has a single responsibility
# Open/Closed Principle: Functions are open for extension but closed for modification
# Dependency Inversion Principle: High-level modules don't depend on low-level modules, both depend on abstractions

logger = logging.getLogger(__name__)

@require_http_methods(["GET"])
def product_list_api(request):
    """
    Retrieve a list of all products.

    Returns:
    - JsonResponse: A JSON array containing details of all products
    """
    try:
        products = Product.objects.all()
        product_list = [create_product_dict(product) for product in products]
        return JsonResponse(product_list, safe=False)
    except Exception as e:
        logger.error(f"Error in product_list_api: {str(e)}")
        return JsonResponse({"error": "An error occurred while retrieving products"}, status=500)

@require_http_methods(["GET"])
def product_detail_api(request, product_id):
    """
    Retrieve details of a specific product.

    Args:
    - product_id (int): The ID of the product

    Returns:
    - JsonResponse: A JSON object containing details of the specified product
    """
    try:
        product = get_object_or_404(Product, id=product_id)
        product_data = create_product_dict(product)
        return JsonResponse(product_data)
    except Product.DoesNotExist:
        return JsonResponse({"error": "Product not found"}, status=404)
    except Exception as e:
        logger.error(f"Error in product_detail_api: {str(e)}")
        return JsonResponse({"error": "An error occurred while retrieving the product"}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def restocking(request, product_id, quantity):
    """
    Update the quantity of a product (typically used for restocking).

    Args:
    - product_id (int): The ID of the product to update
    - quantity (int): The quantity to subtract from the current stock

    Returns:
    - JsonResponse: A JSON object containing a success message or error details
    """
    try:
        product = get_object_or_404(Product, id=product_id)
        update_product_quantity(product, quantity)
        return JsonResponse({"message": "Product quantity updated successfully"})
    except Product.DoesNotExist:
        return JsonResponse({"error": "Product not found"}, status=404)
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        logger.error(f"Error in restocking: {str(e)}")
        return JsonResponse({"error": "An error occurred while updating the product quantity"}, status=500)

def create_product_dict(product):
    """
    Create a dictionary representation of a product.

    Args:
    - product (Product): A Product object

    Returns:
    - dict: A dictionary containing product details
    """
    product_dict = {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "cost": product.cost,
        "category": product.category,
        "quantity": product.quantity,
        "image": product.image,
    }
    logger.info(f"Product image: {product_dict['image']}")
    return product_dict

def update_product_quantity(product, quantity):
    """
    Update the quantity of a product.

    Args:
    - product (Product): The Product object to update
    - quantity (int): The quantity to subtract from the current stock

    Raises:
    - ValueError: If the resulting quantity would be negative
    """
    if product.quantity < quantity:
        raise ValueError("Insufficient stock")
    product.quantity -= quantity
    product.save()