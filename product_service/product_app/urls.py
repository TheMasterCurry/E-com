from django.urls import path
from . import views

urlpatterns = [
    # Product URLs
    path("api/products/", views.product_list_api, name="product_list_api"),
    path("product/<int:product_id>/", views.product_detail_api, name="product_detail"),
    path(
        "api/restocking/<int:product_id>/<int:quantity>/",
        views.restocking,
        name="restocking",
    ),
]
